"""Tests for cache operations."""

import json
import pytest
from pathlib import Path
from unittest.mock import patch

from evm_abi_fetcher import cache
from evm_abi_fetcher.models import ContractABI, FunctionEntry


SAMPLE_ABI = [
    {
        "type": "function",
        "name": "transfer",
        "inputs": [{"name": "to", "type": "address"}, {"name": "amount", "type": "uint256"}],
        "outputs": [{"name": "", "type": "bool"}],
        "stateMutability": "nonpayable",
    },
    {
        "type": "event",
        "name": "Transfer",
        "inputs": [
            {"name": "from", "type": "address", "indexed": True},
            {"name": "to", "type": "address", "indexed": True},
            {"name": "value", "type": "uint256", "indexed": False},
        ],
    },
]

ADDR = "0xdAC17F958D2ee523a2206206994597C13D831ec7"


@pytest.fixture(autouse=True)
def tmp_cache(tmp_path):
    """Redirect cache to tmp dir."""
    with patch.object(cache, "cache_dir", return_value=tmp_path / "abi-cache"):
        yield tmp_path / "abi-cache"


class TestCacheDir:
    def test_returns_path(self):
        p = cache.cache_dir()
        assert isinstance(p, Path)


class TestSetCached:
    def test_write_and_read(self):
        result = cache.set_cached(1, ADDR, SAMPLE_ABI, "etherscan")
        assert isinstance(result, ContractABI)
        assert result.address == ADDR
        assert result.chain_id == 1
        assert result.source == "etherscan"
        assert len(result.functions) == 1
        assert len(result.events) == 1

    def test_file_created(self, tmp_cache):
        cache.set_cached(1, ADDR, SAMPLE_ABI, "etherscan")
        from web3 import Web3
        checksum = Web3.to_checksum_address(ADDR)
        path = tmp_cache / "1" / f"{checksum}.json"
        assert path.exists()

    def test_json_valid(self, tmp_cache):
        cache.set_cached(1, ADDR, SAMPLE_ABI, "etherscan")
        from web3 import Web3
        checksum = Web3.to_checksum_address(ADDR)
        path = tmp_cache / "1" / f"{checksum}.json"
        data = json.loads(path.read_text())
        assert data["chain_id"] == 1
        assert len(data["abi"]) == 2


class TestGetCached:
    def test_miss(self):
        assert cache.get_cached(1, "0x0000000000000000000000000000000000000001") is None

    def test_hit(self):
        cache.set_cached(1, ADDR, SAMPLE_ABI, "etherscan")
        result = cache.get_cached(1, ADDR)
        assert result is not None
        assert result.address == ADDR
        assert len(result.functions) == 1
        assert result.functions[0].name == "transfer"

    def test_different_chain(self):
        cache.set_cached(1, ADDR, SAMPLE_ABI, "etherscan")
        assert cache.get_cached(10, ADDR) is None


class TestClearCache:
    def test_clear_all(self):
        cache.set_cached(1, ADDR, SAMPLE_ABI, "etherscan")
        removed = cache.clear_cache()
        assert removed >= 1
        assert cache.get_cached(1, ADDR) is None

    def test_clear_by_chain(self):
        cache.set_cached(1, ADDR, SAMPLE_ABI, "etherscan")
        cache.set_cached(10, ADDR, SAMPLE_ABI, "etherscan")
        removed = cache.clear_cache(chain_id=1)
        assert removed >= 1
        assert cache.get_cached(10, ADDR) is not None

    def test_clear_by_address(self):
        cache.set_cached(1, ADDR, SAMPLE_ABI, "etherscan")
        removed = cache.clear_cache(chain_id=1, address=ADDR)
        assert removed == 1
        assert cache.get_cached(1, ADDR) is None


class TestListCached:
    def test_empty(self):
        assert cache.list_cached() == []

    def test_with_entries(self):
        cache.set_cached(1, ADDR, SAMPLE_ABI, "etherscan")
        entries = cache.list_cached()
        assert len(entries) == 1
        assert entries[0]["chain_id"] == 1
        assert entries[0]["source"] == "etherscan"
