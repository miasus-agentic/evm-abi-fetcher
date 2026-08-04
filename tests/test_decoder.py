"""Tests for decoder."""

import pytest
from eth_abi import encode as abi_encode
from evm_abi_fetcher.decoder import decode_selector, decode_function_call, decode_event_log
from evm_abi_fetcher.selectors import compute_selector, compute_topic0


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


class TestDecodeSelector:
    def test_transfer(self):
        sel = compute_selector("transfer(address,uint256)")
        calldata = bytes.fromhex(sel.removeprefix("0x")) + b"\x00" * 64
        assert decode_selector(calldata) == sel

    def test_from_hex_string(self):
        sel = compute_selector("transfer(address,uint256)")
        calldata = sel.removeprefix("0x") + "00" * 64
        assert decode_selector(calldata) == sel

    def test_approve(self):
        sel = compute_selector("approve(address,uint256)")
        calldata = bytes.fromhex(sel.removeprefix("0x")) + b"\x00" * 64
        assert decode_selector(calldata) == sel


class TestDecodeFunctionCall:
    def test_transfer(self):
        to = "0x" + "ab" * 20
        amount = 1000
        args = abi_encode(["address", "uint256"], [to, amount])
        sel = compute_selector("transfer(address,uint256)")
        calldata = bytes.fromhex(sel.removeprefix("0x")) + args

        entry, decoded = decode_function_call(SAMPLE_ABI, calldata)
        assert entry.name == "transfer"
        assert entry.selector == sel
        assert decoded[0].lower() == to.lower()
        assert decoded[1] == amount

    def test_approve(self):
        spender = "0x" + "cd" * 20
        amount = 500
        args = abi_encode(["address", "uint256"], [spender, amount])
        sel = compute_selector("approve(address,uint256)")
        calldata = bytes.fromhex(sel.removeprefix("0x")) + args

        entry, decoded = decode_function_call(SAMPLE_ABI, calldata)
        assert entry.name == "approve"
        assert decoded[1] == amount

    def test_unknown_selector(self):
        calldata = b"\xff" * 68
        with pytest.raises(ValueError, match="No function found"):
            decode_function_call(SAMPLE_ABI, calldata)

    def test_decode_from_hex_string(self):
        to = "0x" + "ab" * 20
        amount = 1000
        args = abi_encode(["address", "uint256"], [to, amount])
        sel = compute_selector("transfer(address,uint256)")
        calldata = sel.removeprefix("0x") + args.hex()

        entry, decoded = decode_function_call(SAMPLE_ABI, calldata)
        assert entry.name == "transfer"


class TestDecodeEventLog:
    def test_transfer_event(self):
        from_addr = "0x" + "11" * 20
        to_addr = "0x" + "22" * 20
        value = 1000

        topic0 = compute_topic0("Transfer(address,address,uint256)")
        topic1 = "0x" + "00" * 12 + "11" * 20  # from, left-padded
        topic2 = "0x" + "00" * 12 + "22" * 20  # to, left-padded
        data = abi_encode(["uint256"], [value])

        entry, decoded = decode_event_log(
            SAMPLE_ABI,
            [topic0, topic1, topic2],
            data,
        )
        assert entry.name == "Transfer"
        assert decoded[2] == value
