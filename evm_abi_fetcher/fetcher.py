"""Core fetcher: fetch ABI from multiple sources with fallback and caching."""

from __future__ import annotations

import os
from typing import Optional

from evm_abi_fetcher import cache
from evm_abi_fetcher.models import ContractABI
from evm_abi_fetcher import sources

# Source order for fallback
_DEFAULT_SOURCES = ["etherscan", "sourcify", "blockscout"]


def fetch_abi(
    address: str,
    chain_id: int = 1,
    source: Optional[str] = None,
    api_key: Optional[str] = None,
    force: bool = False,
) -> ContractABI:
    """Fetch contract ABI. Uses cache unless force=True.

    Args:
        address: Contract address (checksummed or not).
        chain_id: Chain ID (default 1 = Ethereum mainnet).
        source: Specific source ("etherscan", "sourcify", "blockscout").
                If None, tries all in order.
        api_key: Etherscan API key (optional).
        force: If True, bypass cache.

    Returns:
        ContractABI with parsed functions and events.
    """
    if not force:
        cached = cache.get_cached(chain_id, address)
        if cached is not None:
            return cached

    if not api_key:
        api_key = os.environ.get("ETHERSCAN_API_KEY")

    sources_to_try = [source] if source else _DEFAULT_SOURCES

    last_error: Optional[Exception] = None
    for src in sources_to_try:
        try:
            if src == "etherscan":
                abi = sources.fetch_from_etherscan(address, chain_id, api_key)
            elif src == "sourcify":
                abi = sources.fetch_from_sourcify(address, chain_id)
            elif src == "blockscout":
                abi = sources.fetch_from_blockscout(address, chain_id)
            else:
                raise ValueError(f"Unknown source: {src}")

            return cache.set_cached(chain_id, address, abi, src)
        except Exception as e:
            last_error = e
            continue

    raise RuntimeError(
        f"Failed to fetch ABI from {sources_to_try}: {last_error}"
    )
