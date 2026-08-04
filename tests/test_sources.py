"""Tests for sources (mocked HTTP)."""

import json
import pytest
from unittest.mock import patch, MagicMock

from evm_abi_fetcher.sources import (
    fetch_from_etherscan,
    fetch_from_sourcify,
    fetch_from_blockscout,
)

ADDR = "0xdAC17F958D2ee523a2206206994597C13D831ec7"


SAMPLE_ABI = [
    {"type": "function", "name": "transfer", "inputs": [], "outputs": []},
]


class TestFetchFromEtherscan:
    @patch("evm_abi_fetcher.sources.requests.get")
    def test_success(self, mock_get):
        resp = MagicMock()
        resp.json.return_value = {"status": "1", "result": json.dumps(SAMPLE_ABI)}
        resp.raise_for_status = MagicMock()
        mock_get.return_value = resp

        result = fetch_from_etherscan(ADDR, 1, api_key="test")
        assert result == SAMPLE_ABI
        mock_get.assert_called_once()

    @patch("evm_abi_fetcher.sources.requests.get")
    def test_not_verified(self, mock_get):
        resp = MagicMock()
        resp.json.return_value = {"status": "0", "result": "Contract source code not verified"}
        resp.raise_for_status = MagicMock()
        mock_get.return_value = resp

        with pytest.raises(RuntimeError, match="not verified"):
            fetch_from_etherscan(ADDR, 1, api_key="test")

    @patch("evm_abi_fetcher.sources.requests.get")
    def test_chain_endpoint(self, mock_get):
        resp = MagicMock()
        resp.json.return_value = {"status": "1", "result": json.dumps(SAMPLE_ABI)}
        resp.raise_for_status = MagicMock()
        mock_get.return_value = resp

        fetch_from_etherscan(ADDR, 42161, api_key="test")
        call_args = mock_get.call_args
        assert "arbiscan.io" in call_args[0][0]

    @patch("evm_abi_fetcher.sources.requests.get")
    def test_base_chain(self, mock_get):
        resp = MagicMock()
        resp.json.return_value = {"status": "1", "result": json.dumps(SAMPLE_ABI)}
        resp.raise_for_status = MagicMock()
        mock_get.return_value = resp

        fetch_from_etherscan(ADDR, 8453, api_key="test")
        call_args = mock_get.call_args
        assert "basescan.org" in call_args[0][0]


class TestFetchFromSourcify:
    @patch("evm_abi_fetcher.sources.requests.get")
    def test_full_match(self, mock_get):
        file_content = json.dumps({"abi": SAMPLE_ABI})
        resp = MagicMock()
        resp.status_code = 200
        resp.json.return_value = {"files": [{"name": "contract.json", "content": file_content}]}
        mock_get.return_value = resp

        result = fetch_from_sourcify(ADDR, 1)
        assert result == SAMPLE_ABI

    @patch("evm_abi_fetcher.sources.requests.get")
    def test_not_found(self, mock_get):
        resp = MagicMock()
        resp.status_code = 404
        mock_get.return_value = resp

        with pytest.raises(RuntimeError, match="not found"):
            fetch_from_sourcify(ADDR, 1)


class TestFetchFromBlockscout:
    @patch("evm_abi_fetcher.sources.requests.get")
    def test_success(self, mock_get):
        resp = MagicMock()
        resp.json.return_value = {"abi": SAMPLE_ABI}
        resp.raise_for_status = MagicMock()
        mock_get.return_value = resp

        result = fetch_from_blockscout(ADDR, 1)
        assert result == SAMPLE_ABI

    @patch("evm_abi_fetcher.sources.requests.get")
    def test_no_abi(self, mock_get):
        resp = MagicMock()
        resp.json.return_value = {"abi": None}
        resp.raise_for_status = MagicMock()
        mock_get.return_value = resp

        with pytest.raises(RuntimeError, match="no ABI"):
            fetch_from_blockscout(ADDR, 1)
