"""Encode function calls from ABI or raw types."""

from __future__ import annotations

from typing import Any, Union

from eth_abi import encode as abi_encode
from evm_abi_fetcher.selectors import compute_selector


def encode_function_call(
    abi: list[dict],
    function_name: str,
    args: list[Any],
) -> bytes:
    """Encode a function call given ABI, function name, and args.

    Returns full calldata (4-byte selector + encoded args).
    Raises ValueError if function not found.
    """
    for item in abi:
        if item.get("type") != "function":
            continue
        if item["name"] != function_name:
            continue

        types = [inp["type"] for inp in item.get("inputs", [])]
        selector = compute_selector(
            f"{function_name}({','.join(types)})"
        )
        encoded_args = abi_encode(types, args)
        return bytes.fromhex(selector.removeprefix("0x")) + encoded_args

    raise ValueError(f"Function '{function_name}' not found in ABI")


def encode_with_selector(
    selector: str,
    types: list[str],
    args: list[Any],
) -> bytes:
    """Encode calldata given a 4-byte selector, types, and args.

    >>> encode_with_selector("0xa9059cbb", ["address", "uint256"], [...])
    """
    selector_bytes = bytes.fromhex(selector.removeprefix("0x"))
    if len(selector_bytes) != 4:
        raise ValueError(f"Selector must be 4 bytes, got {len(selector_bytes)}")
    encoded_args = abi_encode(types, args)
    return selector_bytes + encoded_args
