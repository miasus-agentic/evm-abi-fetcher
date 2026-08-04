"""Tests for selector computation."""

import pytest
from evm_abi_fetcher.selectors import compute_selector, compute_topic0


class TestComputeSelector:
    def test_transfer(self):
        assert compute_selector("transfer(address,uint256)") == "0xa9059cbb"

    def test_approve(self):
        assert compute_selector("approve(address,uint256)") == "0x095ea7b3"

    def test_transfer_from(self):
        assert compute_selector("transferFrom(address,address,uint256)") == "0x23b872dd"

    def test_balance_of(self):
        assert compute_selector("balanceOf(address)") == "0x70a08231"

    def test_name(self):
        assert compute_selector("name()") == "0x06fdde03"

    def test_symbol(self):
        assert compute_selector("symbol()") == "0x95d89b41"

    def test_decimals(self):
        assert compute_selector("decimals()") == "0x313ce567"

    def test_total_supply(self):
        assert compute_selector("totalSupply()") == "0x18160ddd"

    def test_selector_is_10_chars(self):
        sel = compute_selector("transfer(address,uint256)")
        assert len(sel) == 10  # 0x + 8 hex chars

    def test_selector_starts_with_0x(self):
        sel = compute_selector("transfer(address,uint256)")
        assert sel.startswith("0x")


class TestComputeTopic0:
    def test_transfer_event(self):
        topic = compute_topic0("Transfer(address,address,uint256)")
        assert topic == "0xddf252ad1be2c89b69c2b068fc378daa952ba7f163c4a11628f55a4df523b3ef"

    def test_approval_event(self):
        topic = compute_topic0("Approval(address,address,uint256)")
        assert topic == "0x8c5be1e5ebec7d5bd14f71427d1e84f3dd0314c0f7b2291e5b200ac8c7c3b925"

    def test_topic0_is_66_chars(self):
        topic = compute_topic0("Transfer(address,address,uint256)")
        assert len(topic) == 66  # 0x + 64 hex chars
