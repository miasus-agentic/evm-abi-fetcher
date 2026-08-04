"""Data models for ABI entries."""

from __future__ import annotations

from dataclasses import dataclass, field


@dataclass
class FunctionEntry:
    name: str
    selector: str  # 4-byte hex (0x...)
    inputs: list[dict] = field(default_factory=list)
    outputs: list[dict] = field(default_factory=list)
    state_mutability: str = "nonpayable"


@dataclass
class EventEntry:
    name: str
    topic0: str  # keccak256 signature
    inputs: list[dict] = field(default_factory=list)


@dataclass
class ContractABI:
    address: str
    chain_id: int
    abi: list[dict] = field(default_factory=list)
    functions: list[FunctionEntry] = field(default_factory=list)
    events: list[EventEntry] = field(default_factory=list)
    source: str = ""
    fetched_at: float = 0.0
