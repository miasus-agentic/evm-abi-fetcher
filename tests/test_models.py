"""Tests for models."""

import pytest
from evm_abi_fetcher.models import FunctionEntry, EventEntry, ContractABI


class TestFunctionEntry:
    def test_create_minimal(self):
        f = FunctionEntry(name="transfer", selector="0xa9059cbb")
        assert f.name == "transfer"
        assert f.selector == "0xa9059cbb"
        assert f.inputs == []
        assert f.outputs == []
        assert f.state_mutability == "nonpayable"

    def test_create_with_inputs(self):
        inputs = [{"name": "to", "type": "address"}, {"name": "amount", "type": "uint256"}]
        f = FunctionEntry(name="transfer", selector="0xa9059cbb", inputs=inputs)
        assert len(f.inputs) == 2
        assert f.inputs[0]["name"] == "to"

    def test_create_with_outputs(self):
        outputs = [{"name": "", "type": "bool"}]
        f = FunctionEntry(name="transfer", selector="0xa9059cbb", outputs=outputs)
        assert f.outputs[0]["type"] == "bool"


class TestEventEntry:
    def test_create(self):
        topic0 = "0xddf252ad1be2c89b69c2b068fc378daa952ba7f163c4a11628f55a4df523b3ef"
        e = EventEntry(name="Transfer", topic0=topic0)
        assert e.name == "Transfer"
        assert e.topic0.startswith("0x")
        assert e.inputs == []

    def test_create_with_inputs(self):
        inputs = [
            {"name": "from", "type": "address", "indexed": True},
            {"name": "to", "type": "address", "indexed": True},
            {"name": "value", "type": "uint256", "indexed": False},
        ]
        e = EventEntry(name="Transfer", topic0="0xabc", inputs=inputs)
        assert len(e.inputs) == 3
        assert e.inputs[0]["indexed"] is True


class TestContractABI:
    def test_create(self):
        c = ContractABI(address="0x1234", chain_id=1)
        assert c.address == "0x1234"
        assert c.chain_id == 1
        assert c.abi == []
        assert c.functions == []
        assert c.events == []
        assert c.source == ""
        assert c.fetched_at == 0.0

    def test_create_full(self):
        fns = [FunctionEntry(name="transfer", selector="0xa9059cbb")]
        evs = [EventEntry(name="Transfer", topic0="0xabc")]
        c = ContractABI(
            address="0x1234",
            chain_id=1,
            abi=[{"type": "function", "name": "transfer"}],
            functions=fns,
            events=evs,
            source="etherscan",
            fetched_at=1000.0,
        )
        assert len(c.functions) == 1
        assert len(c.events) == 1
        assert c.source == "etherscan"
