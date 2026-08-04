#!/usr/bin/env python3
"""Encode an ERC-20 transfer call without fetching the full ABI."""

from evm_abi_fetcher import encode_with_selector, compute_selector

# ERC-20 transfer signature
TRANSFER_SIG = "transfer(address,uint256)"
selector = compute_selector(TRANSFER_SIG)
print(f"Selector: {selector}")

# Encode transfer to Vitalik's address for 1 USDT (6 decimals)
to = "0xd8dA6BF26964aF9D7eEd9e03E53415D37aA96045"
amount = 1_000_000  # 1 USDT

calldata = encode_with_selector(
    selector,
    ["address", "uint256"],
    [to, amount],
)
print(f"Calldata: 0x{calldata.hex()}")
print(f"Length: {len(calldata)} bytes")
