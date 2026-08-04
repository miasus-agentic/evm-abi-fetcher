"""Compute 4-byte function selectors and event topic0 from signatures."""

from __future__ import annotations

from web3 import Web3


_w3 = Web3()


def compute_selector(signature: str) -> str:
    """Compute 4-byte function selector from signature.

    Examples:
        >>> compute_selector("transfer(address,uint256)")
        '0xa9059cbb'
    """
    digest = _w3.keccak(text=signature)
    hex_str = digest.hex()
    # HexBytes.hex() returns with 0x prefix
    if hex_str.startswith("0x"):
        return "0x" + hex_str[2:10]
    return "0x" + hex_str[:8]


def compute_topic0(event_signature: str) -> str:
    """Compute topic0 (keccak256) for an event signature.

    Examples:
        >>> compute_topic0("Transfer(address,address,uint256)")
        '0xddf252ad1be2c89b69c2b068fc378daa952ba7f163c4a11628f55a4df523b3ef'
    """
    digest = _w3.keccak(text=event_signature)
    hex_str = digest.hex()
    if hex_str.startswith("0x"):
        return hex_str
    return "0x" + hex_str
