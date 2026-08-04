"""Decode function selectors, calldata, and event logs."""

from __future__ import annotations

from typing import Any, Optional, Union

from eth_abi import decode as abi_decode
from evm_abi_fetcher.models import ContractABI, EventEntry, FunctionEntry
from evm_abi_fetcher.selectors import compute_selector


def decode_selector(calldata: Union[bytes, str]) -> str:
    """Extract 4-byte selector from calldata.

    >>> decode_selector(bytes.fromhex("a9059cbb" + "0"*64))
    '0xa9059cbb'
    """
    if isinstance(calldata, str):
        calldata = bytes.fromhex(calldata.removeprefix("0x"))
    return "0x" + calldata[:4].hex()


def decode_function_call(
    abi: list[dict],
    calldata: Union[bytes, str],
) -> tuple[FunctionEntry, list[Any]]:
    """Decode a function call from ABI and calldata.

    Returns (FunctionEntry, decoded_args).
    Raises ValueError if selector not found or decoding fails.
    """
    if isinstance(calldata, str):
        calldata = bytes.fromhex(calldata.removeprefix("0x"))

    selector_hex = "0x" + calldata[:4].hex()

    # Find matching function in ABI
    for item in abi:
        if item.get("type") != "function":
            continue
        sig_parts = ",".join(i["type"] for i in item.get("inputs", []))
        sig = f"{item['name']}({sig_parts})"
        if compute_selector(sig) == selector_hex:
            # Decode args
            types = [i["type"] for i in item.get("inputs", [])]
            if types:
                decoded = abi_decode(types, calldata[4:])
            else:
                decoded = []

            entry = FunctionEntry(
                name=item["name"],
                selector=selector_hex,
                inputs=item.get("inputs", []),
                outputs=item.get("outputs", []),
                state_mutability=item.get("stateMutability", "nonpayable"),
            )
            return entry, list(decoded)

    raise ValueError(f"No function found for selector {selector_hex}")


def decode_event_log(
    abi: list[dict],
    topics: list[Union[bytes, str]],
    data: Union[bytes, str],
) -> tuple[EventEntry, list[Any]]:
    """Decode an event log from ABI, topics, and data.

    Returns (EventEntry, decoded_values).
    """
    if isinstance(data, str):
        data = bytes.fromhex(data.removeprefix("0x"))

    topic0_bytes = topics[0] if isinstance(topics[0], bytes) else bytes.fromhex(topics[0].removeprefix("0x"))
    topic0_hex = "0x" + topic0_bytes.hex()

    for item in abi:
        if item.get("type") != "event":
            continue
        sig_parts = ",".join(i["type"] for i in item.get("inputs", []))
        sig = f"{item['name']}({sig_parts})"
        from evm_abi_fetcher.selectors import compute_topic0
        if compute_topic0(sig) == topic0_hex:
            indexed = []
            non_indexed = []
            for inp in item.get("inputs", []):
                if inp.get("indexed"):
                    indexed.append(inp)
                else:
                    non_indexed.append(inp)

            decoded_non_indexed = []
            if non_indexed:
                types = [i["type"] for i in non_indexed]
                decoded_non_indexed = list(abi_decode(types, data))

            # Reconstruct full decoded list
            decoded = []
            indexed_idx = 1  # skip topic0
            non_indexed_idx = 0
            for inp in item.get("inputs", []):
                if inp.get("indexed"):
                    # Topic values are 32 bytes, decode as the type
                    t = inp["type"]
                    raw = topics[indexed_idx]
                    if isinstance(raw, str):
                        raw = bytes.fromhex(raw.removeprefix("0x"))
                    decoded.append(abi_decode([t], raw)[0])
                    indexed_idx += 1
                else:
                    decoded.append(decoded_non_indexed[non_indexed_idx])
                    non_indexed_idx += 1

            entry = EventEntry(
                name=item["name"],
                topic0=topic0_hex,
                inputs=item.get("inputs", []),
            )
            return entry, decoded

    raise ValueError(f"No event found for topic0 {topic0_hex}")
