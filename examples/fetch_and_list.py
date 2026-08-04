#!/usr/bin/env python3
"""Fetch a contract ABI and list its functions and events."""

from evm_abi_fetcher import fetch_abi

# USDT on Ethereum mainnet
ADDRESS = "0xdAC17F958D2ee523a2206206994597C13D831ec7"
CHAIN_ID = 1

print(f"Fetching ABI for {ADDRESS}...")
contract = fetch_abi(ADDRESS, chain_id=CHAIN_ID, source="etherscan")

print(f"\nSource: {contract.source}")
print(f"Functions ({len(contract.functions)}):")
for fn in contract.functions:
    inputs = ", ".join(f"{i['name']}:{i['type']}" for i in fn.inputs)
    print(f"  {fn.selector} {fn.name}({inputs}) [{fn.state_mutability}]")

print(f"\nEvents ({len(contract.events)}):")
for ev in contract.events:
    inputs = ", ".join(
        f"{i['name']}:{i['type']}{'*' if i.get('indexed') else ''}"
        for i in ev.inputs
    )
    print(f"  {ev.topic0[:18]}… {ev.name}({inputs})")
