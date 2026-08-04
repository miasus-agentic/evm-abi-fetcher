"""Local file-based ABI cache stored in ~/.evm-abi-cache/."""

from __future__ import annotations

import json
import os
import time
from pathlib import Path
from typing import Optional

from evm_abi_fetcher.models import ContractABI, EventEntry, FunctionEntry
from evm_abi_fetcher.selectors import compute_selector, compute_topic0


def cache_dir() -> Path:
    """Return the cache directory path."""
    return Path(os.path.expanduser("~/.evm-abi-cache"))


def _cache_path(chain_id: int, address: str) -> Path:
    from web3 import Web3
    checksum = Web3.to_checksum_address(address)
    return cache_dir() / str(chain_id) / f"{checksum}.json"


def _parse_abi(abi: list[dict]) -> tuple[list[FunctionEntry], list[EventEntry]]:
    functions: list[FunctionEntry] = []
    events: list[EventEntry] = []

    for item in abi:
        if item.get("type") == "function":
            sig_parts = ",".join(i["type"] for i in item.get("inputs", []))
            sig = f"{item['name']}({sig_parts})"
            functions.append(FunctionEntry(
                name=item["name"],
                selector=compute_selector(sig),
                inputs=item.get("inputs", []),
                outputs=item.get("outputs", []),
                state_mutability=item.get("stateMutability", "nonpayable"),
            ))
        elif item.get("type") == "event":
            sig_parts = ",".join(i["type"] for i in item.get("inputs", []))
            sig = f"{item['name']}({sig_parts})"
            events.append(EventEntry(
                name=item["name"],
                topic0=compute_topic0(sig),
                inputs=item.get("inputs", []),
            ))

    return functions, events


def get_cached(chain_id: int, address: str) -> Optional[ContractABI]:
    """Return cached ContractABI or None."""
    path = _cache_path(chain_id, address)
    if not path.exists():
        return None

    try:
        data = json.loads(path.read_text())
        functions = [FunctionEntry(**f) for f in data.get("functions", [])]
        events = [EventEntry(**e) for e in data.get("events", [])]
        return ContractABI(
            address=data["address"],
            chain_id=data["chain_id"],
            abi=data["abi"],
            functions=functions,
            events=events,
            source=data.get("source", ""),
            fetched_at=data.get("fetched_at", 0.0),
        )
    except (json.JSONDecodeError, KeyError):
        return None


def set_cached(
    chain_id: int,
    address: str,
    abi: list[dict],
    source: str,
) -> ContractABI:
    """Store ABI in cache and return ContractABI."""
    from web3 import Web3
    checksum = Web3.to_checksum_address(address)
    functions, events = _parse_abi(abi)

    contract = ContractABI(
        address=checksum,
        chain_id=chain_id,
        abi=abi,
        functions=functions,
        events=events,
        source=source,
        fetched_at=time.time(),
    )

    path = _cache_path(chain_id, address)
    path.parent.mkdir(parents=True, exist_ok=True)

    out = {
        "address": contract.address,
        "chain_id": contract.chain_id,
        "abi": contract.abi,
        "functions": [
            {"name": f.name, "selector": f.selector, "inputs": f.inputs,
             "outputs": f.outputs, "state_mutability": f.state_mutability}
            for f in contract.functions
        ],
        "events": [
            {"name": e.name, "topic0": e.topic0, "inputs": e.inputs}
            for e in contract.events
        ],
        "source": contract.source,
        "fetched_at": contract.fetched_at,
    }
    path.write_text(json.dumps(out, indent=2))
    return contract


def clear_cache(
    chain_id: Optional[int] = None,
    address: Optional[str] = None,
) -> int:
    """Clear cached ABIs. Returns count of files removed."""
    base = cache_dir()
    if not base.exists():
        return 0

    removed = 0
    if address and chain_id:
        path = _cache_path(chain_id, address)
        if path.exists():
            path.unlink()
            removed = 1
    elif chain_id:
        chain_dir = base / str(chain_id)
        if chain_dir.exists():
            for f in chain_dir.glob("*.json"):
                f.unlink()
                removed += 1
            try:
                chain_dir.rmdir()
            except OSError:
                pass
    else:
        for chain_dir in base.iterdir():
            if chain_dir.is_dir():
                for f in chain_dir.glob("*.json"):
                    f.unlink()
                    removed += 1
                try:
                    chain_dir.rmdir()
                except OSError:
                    pass
        try:
            base.rmdir()
        except OSError:
            pass

    return removed


def list_cached() -> list[dict]:
    """Return list of cached entries as dicts."""
    base = cache_dir()
    if not base.exists():
        return []

    results = []
    for chain_dir in sorted(base.iterdir()):
        if not chain_dir.is_dir():
            continue
        for f in sorted(chain_dir.glob("*.json")):
            try:
                data = json.loads(f.read_text())
                results.append({
                    "chain_id": data.get("chain_id"),
                    "address": data.get("address"),
                    "source": data.get("source", ""),
                    "fetched_at": data.get("fetched_at", 0),
                })
            except (json.JSONDecodeError, KeyError):
                continue

    return results
