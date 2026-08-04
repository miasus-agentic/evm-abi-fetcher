# evm-abi-fetcher

[![Python 3.10+](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

**Fetch, cache, decode, and encode EVM smart contract ABIs from multiple sources.**

Decode any calldata, explore contract interfaces, and encode function calls — all from CLI or Python.

## Features

- **Multi-source fetching**: Etherscan, Sourcify, Blockscout with automatic fallback
- **Local caching**: ABIs cached in `~/.evm-abi-cache/` — fetch once, use offline
- **Decode calldata**: Decode function calls and event logs using cached ABIs
- **Encode calls**: Generate calldata from function name + args
- **Selector tools**: Compute 4-byte selectors from signatures
- **Multi-chain**: Ethereum, Base, Arbitrum, Optimism, Polygon, Sepolia

## Installation

```bash
pip install .

# Or with dev dependencies
pip install -e ".[dev]"
```

## Quick Start

### CLI

```bash
# Fetch and cache ABI
evm-abi fetch 0xdAC17F958D2ee523a2206206994597C13D831ec7 --chain 1

# List functions
evm-abi list 0xdAC17F958D2ee523a2206206994597C13D831ec7 --chain 1

# List events
evm-abi list 0xdAC17F958D2ee523a2206206994597C13D831ec7 --chain 1 --events

# Decode calldata
evm-abi decode a9059cbb000000000000000000000000... --address 0xdAC17F958D2ee523a2206206994597C13D831ec7 --chain 1

# Encode function call
evm-abi encode 0xdAC17F958D2ee523a2206206994597C13D831ec7 transfer 0xRecipient 1000000 --chain 1

# Compute selector
evm-abi selector "transfer(address,uint256)"
# => 0xa9059cbb

# Cache management
evm-abi cache list
evm-abi cache clear --chain 1
```

### Python API

```python
from evm_abi_fetcher import fetch_abi, encode_function_call, compute_selector

# Fetch ABI (cached automatically)
contract = fetch_abi("0xdAC17F958D2ee523a2206206994597C13D831ec7", chain_id=1)

# List functions
for fn in contract.functions:
    print(f"{fn.selector} {fn.name}")

# Encode a call
calldata = encode_function_call(
    contract.abi,
    "transfer",
    ["0xRecipient", 1000000],
)

# Compute selector
sel = compute_selector("transfer(address,uint256)")  # "0xa9059cbb"
```

## Architecture

```
┌─────────────┐     ┌──────────────┐     ┌─────────────┐
│   Sources   │     │    Cache     │     │   Models    │
│  Etherscan  │────▶│  ~/.evm-abi  │────▶│ ContractABI │
│  Sourcify   │     │   -cache/    │     │  Function   │
│  Blockscout │     └──────────────┘     │  Event      │
└─────────────┘           │              └─────────────┘
                          │
              ┌───────────┴───────────┐
              │                       │
        ┌─────┴─────┐          ┌─────┴─────┐
        │  Decoder  │          │  Encoder  │
        │  selector │          │  calldata │
        │  events   │          │           │
        └───────────┘          └───────────┘
```

## Supported Chains

| Chain     | Chain ID | Explorer API           |
|-----------|----------|------------------------|
| Ethereum  | 1        | api.etherscan.io       |
| Optimism  | 10       | api-optimistic.etherscan.io |
| Arbitrum  | 42161    | api.arbiscan.io        |
| Base      | 8453     | api.basescan.org       |
| Polygon   | 137      | api.polygonscan.com    |
| Sepolia   | 11155111 | api-sepolia.etherscan.io |

## Environment Variables

| Variable           | Description              |
|--------------------|--------------------------|
| `ETHERSCAN_API_KEY`| Etherscan API key (optional, increases rate limit) |

## License

MIT
