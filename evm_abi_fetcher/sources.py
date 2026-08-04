"""API clients for fetching ABIs from Etherscan, Sourcify, and Blockscout."""

from __future__ import annotations

import json
import os
import time
from typing import Optional

import requests

# Chain-specific Etherscan endpoints
ETHERSCAN_ENDPOINTS: dict[int, str] = {
    1: "https://api.etherscan.io/api",
    10: "https://api-optimistic.etherscan.io/api",
    42161: "https://api.arbiscan.io/api",
    8453: "https://api.basescan.org/api",
    137: "https://api.polygonscan.com/api",
    11155111: "https://api-sepolia.etherscan.io/api",
}

# Chain-specific Blockscout endpoints
BLOCKSCOUT_ENDPOINTS: dict[int, str] = {
    1: "https://eth.blockscout.com/api/v2",
    10: "https://optimism.blockscout.com/api/v2",
    42161: "https://arbitrum.blockscout.com/api/v2",
    8453: "https://base.blockscout.com/api/v2",
    137: "https://polygon.blockscout.com/api/v2",
    11155111: "https://eth-sepolia.blockscout.com/api/v2",
}

SOURCIFY_BASE = "https://sourcify.dev/server"

# Rate-limit state
_last_etherscan_call: float = 0.0
ETHERSCAN_RATE_LIMIT = 0.21  # ~5 req/sec without key


def _etherscan_base(chain_id: int) -> str:
    return ETHERSCAN_ENDPOINTS.get(chain_id, "https://api.etherscan.io/api")


def _blockscout_base(chain_id: int) -> str:
    return BLOCKSCOUT_ENDPOINTS.get(chain_id, "https://eth.blockscout.com/api/v2")


def _checksum(address: str) -> str:
    """Return checksummed address (no web3 dep, simple title-case hex)."""
    from web3 import Web3
    return Web3.to_checksum_address(address)


def fetch_from_etherscan(
    address: str,
    chain_id: int,
    api_key: Optional[str] = None,
) -> list[dict]:
    """Fetch ABI from Etherscan-compatible API.

    Raises RuntimeError on API errors.
    """
    global _last_etherscan_call

    # Rate limit
    elapsed = time.time() - _last_etherscan_call
    if elapsed < ETHERSCAN_RATE_LIMIT and not api_key:
        time.sleep(ETHERSCAN_RATE_LIMIT - elapsed)

    base = _etherscan_base(chain_id)
    params = {
        "module": "contract",
        "action": "getabi",
        "address": _checksum(address),
    }
    if api_key:
        params["apikey"] = api_key

    _last_etherscan_call = time.time()
    resp = requests.get(base, params=params, timeout=30)
    resp.raise_for_status()

    data = resp.json()
    if data.get("status") == "0" or data.get("result") == "Contract source code not verified":
        raise RuntimeError(f"Etherscan: {data.get('result', 'Unknown error')}")

    return json.loads(data["result"])


def fetch_from_sourcify(address: str, chain_id: int) -> list[dict]:
    """Fetch ABI from Sourcify API.

    Tries full match first, then partial match.
    Raises RuntimeError if not found.
    """
    addr = _checksum(address)
    for match_type in ("full_match", "partial_match"):
        url = f"{SOURCIFY_BASE}/files/contracts/{match_type}/{chain_id}/{addr}"
        resp = requests.get(url, timeout=30)
        if resp.status_code == 200:
            files = resp.json().get("files", [])
            for f in files:
                if f.get("name", "").endswith(".json") and "abi" in f.get("content", ""):
                    content = json.loads(f["content"])
                    if "abi" in content:
                        return content["abi"]
            # Try top-level ABI
            for f in files:
                if f.get("name", "").endswith(".json"):
                    content = json.loads(f["content"])
                    if isinstance(content, list):
                        return content
                    if "abi" in content:
                        return content["abi"]

    raise RuntimeError(f"Sourcify: ABI not found for {addr} on chain {chain_id}")


def fetch_from_blockscout(address: str, chain_id: int) -> list[dict]:
    """Fetch ABI from Blockscout API.

    Raises RuntimeError on errors.
    """
    base = _blockscout_base(chain_id)
    url = f"{base}/smart-contracts/{_checksum(address)}"
    resp = requests.get(url, timeout=30)
    resp.raise_for_status()

    data = resp.json()
    abi = data.get("abi")
    if not abi:
        raise RuntimeError(f"Blockscout: no ABI for {address}")

    return abi
