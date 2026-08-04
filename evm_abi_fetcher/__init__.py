"""evm-abi-fetcher: Fetch, cache, decode, and encode EVM smart contract ABIs."""

__version__ = "0.1.0"

from evm_abi_fetcher.models import ContractABI, EventEntry, FunctionEntry
from evm_abi_fetcher.fetcher import fetch_abi
from evm_abi_fetcher.cache import get_cached, set_cached, clear_cache
from evm_abi_fetcher.decoder import decode_selector, decode_function_call, decode_event_log
from evm_abi_fetcher.encoder import encode_function_call, encode_with_selector
from evm_abi_fetcher.selectors import compute_selector, compute_topic0

__all__ = [
    "ContractABI",
    "EventEntry",
    "FunctionEntry",
    "fetch_abi",
    "get_cached",
    "set_cached",
    "clear_cache",
    "decode_selector",
    "decode_function_call",
    "decode_event_log",
    "encode_function_call",
    "encode_with_selector",
    "compute_selector",
    "compute_topic0",
]
