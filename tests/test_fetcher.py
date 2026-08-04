"""Tests for fetcher (integration with cache + sources)."""

import pytest
from unittest.mock import patch, MagicMock

from evm_abi_fetcher.fetcher import fetch_abi
from evm_abi_fetcher.models import ContractABI

ADDR = "0xdAC17F958D2ee523a2206206994597C13D831ec7"
SAMPLE_ABI = [
    {
        "type": "function",
        "name": "transfer",
        "inputs": [{"name": "to", "type": "address"}, {"name": "amount", "type": "uint256"}],
        "outputs": [{"name": "", "type": "bool"}],
        "stateMutability": "nonpayable",
    },
]


class TestFetchAbi:
    @patch("evm_abi_fetcher.fetcher.cache")
    @patch("evm_abi_fetcher.fetcher.sources")
    def test_fetch_from_etherscan(self, mock_sources, mock_cache):
        mock_cache.get_cached.return_value = None
        mock_sources.fetch_from_etherscan.return_value = SAMPLE_ABI
        mock_cache.set_cached.return_value = ContractABI(
            address=ADDR, chain_id=1, abi=SAMPLE_ABI, source="etherscan"
        )

        result = fetch_abi(ADDR, chain_id=1, source="etherscan")
        assert result.source == "etherscan"
        mock_sources.fetch_from_etherscan.assert_called_once()

    @patch("evm_abi_fetcher.fetcher.cache")
    @patch("evm_abi_fetcher.fetcher.sources")
    def test_uses_cache(self, mock_sources, mock_cache):
        cached = ContractABI(address=ADDR, chain_id=1, abi=SAMPLE_ABI, source="etherscan")
        mock_cache.get_cached.return_value = cached

        result = fetch_abi(ADDR, chain_id=1)
        assert result == cached
        mock_sources.fetch_from_etherscan.assert_not_called()

    @patch("evm_abi_fetcher.fetcher.cache")
    @patch("evm_abi_fetcher.fetcher.sources")
    def test_force_bypass_cache(self, mock_sources, mock_cache):
        mock_cache.get_cached.return_value = None
        mock_sources.fetch_from_etherscan.return_value = SAMPLE_ABI
        mock_cache.set_cached.return_value = ContractABI(
            address=ADDR, chain_id=1, abi=SAMPLE_ABI, source="etherscan"
        )

        result = fetch_abi(ADDR, chain_id=1, source="etherscan", force=True)
        mock_cache.get_cached.assert_not_called()

    @patch("evm_abi_fetcher.fetcher.cache")
    @patch("evm_abi_fetcher.fetcher.sources")
    def test_fallback_on_error(self, mock_sources, mock_cache):
        mock_cache.get_cached.return_value = None
        mock_sources.fetch_from_etherscan.side_effect = RuntimeError("fail")
        mock_sources.fetch_from_sourcify.return_value = SAMPLE_ABI
        mock_cache.set_cached.return_value = ContractABI(
            address=ADDR, chain_id=1, abi=SAMPLE_ABI, source="sourcify"
        )

        result = fetch_abi(ADDR, chain_id=1)
        assert result.source == "sourcify"

    @patch("evm_abi_fetcher.fetcher.cache")
    @patch("evm_abi_fetcher.fetcher.sources")
    def test_all_fail_raises(self, mock_sources, mock_cache):
        mock_cache.get_cached.return_value = None
        mock_sources.fetch_from_etherscan.side_effect = RuntimeError("e1")
        mock_sources.fetch_from_sourcify.side_effect = RuntimeError("e2")
        mock_sources.fetch_from_blockscout.side_effect = RuntimeError("e3")

        with pytest.raises(RuntimeError, match="Failed to fetch"):
            fetch_abi(ADDR, chain_id=1)
