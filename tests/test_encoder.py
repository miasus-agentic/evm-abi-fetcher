"""Tests for encoder."""

import pytest
from eth_abi import decode as abi_decode
from evm_abi_fetcher.encoder import encode_function_call, encode_with_selector
from evm_abi_fetcher.selectors import compute_selector


SAMPLE_ABI = [
    {
        "type": "function",
        "name": "transfer",
        "inputs": [{"name": "to", "type": "address"}, {"name": "amount", "type": "uint256"}],
        "outputs": [{"name": "", "type": "bool"}],
        "stateMutability": "nonpayable",
    },
    {
        "type": "function",
        "name": "approve",
        "inputs": [{"name": "spender", "type": "address"}, {"name": "amount", "type": "uint256"}],
        "outputs": [{"name": "", "type": "bool"}],
        "stateMutability": "nonpayable",
    },
]


class TestEncodeFunctionCall:
    def test_transfer(self):
        to = "0x" + "ab" * 20
        amount = 1000
        calldata = encode_function_call(SAMPLE_ABI, "transfer", [to, amount])

        assert len(calldata) == 4 + 64
        sel = compute_selector("transfer(address,uint256)")
        assert calldata[:4].hex() == sel.removeprefix("0x")

        # Decode and verify
        decoded_types = ["address", "uint256"]
        decoded = abi_decode(decoded_types, calldata[4:])
        assert decoded[0].lower() == to.lower()
        assert decoded[1] == amount

    def test_approve(self):
        spender = "0x" + "cd" * 20
        amount = 500
        calldata = encode_function_call(SAMPLE_ABI, "approve", [spender, amount])

        sel = compute_selector("approve(address,uint256)")
        assert calldata[:4].hex() == sel.removeprefix("0x")

    def test_unknown_function(self):
        with pytest.raises(ValueError, match="not found"):
            encode_function_call(SAMPLE_ABI, "nonexistent", [])


class TestEncodeWithSelector:
    def test_transfer(self):
        sel = "0xa9059cbb"
        to = "0x" + "ab" * 20
        amount = 1000
        calldata = encode_with_selector(sel, ["address", "uint256"], [to, amount])

        assert calldata[:4] == bytes.fromhex("a9059cbb")
        assert len(calldata) == 4 + 64

    def test_invalid_selector_length(self):
        with pytest.raises(ValueError, match="4 bytes"):
            encode_with_selector("0xa905", ["uint256"], [1])
