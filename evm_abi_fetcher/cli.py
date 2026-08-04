"""CLI interface for evm-abi-fetcher."""

from __future__ import annotations

import json
import sys
from pathlib import Path

import click
from rich.console import Console
from rich.table import Table

from evm_abi_fetcher import cache, decoder, encoder, fetcher, selectors

console = Console()


@click.group()
@click.version_option(version="0.1.0")
def cli():
    """evm-abi-fetcher: Fetch, cache, decode, and encode EVM contract ABIs."""


@cli.command()
@click.argument("address")
@click.option("--chain", default=1, type=int, help="Chain ID (default: 1)")
@click.option("--source", type=click.Choice(["etherscan", "sourcify", "blockscout"]), help="Specific source")
@click.option("--force", is_flag=True, help="Bypass cache")
@click.option("--api-key", envvar="ETHERSCAN_API_KEY", help="Etherscan API key")
def fetch(address, chain, source, force, api_key):
    """Fetch and cache contract ABI."""
    try:
        result = fetcher.fetch_abi(address, chain, source=source, api_key=api_key, force=force)
        console.print(f"[green]✓[/] Fetched ABI for [bold]{result.address}[/] (chain {result.chain_id})")
        console.print(f"  Source: {result.source}")
        console.print(f"  Functions: {len(result.functions)}")
        console.print(f"  Events: {len(result.events)}")
    except Exception as e:
        console.print(f"[red]✗[/] {e}")
        sys.exit(1)


@cli.command("list")
@click.argument("address")
@click.option("--chain", default=1, type=int, help="Chain ID")
@click.option("--events", is_flag=True, help="Show events instead of functions")
@click.option("--json", "as_json", is_flag=True, help="Output as JSON")
def list_abi(address, chain, events, as_json):
    """List functions or events in a contract ABI."""
    cached = cache.get_cached(chain, address)
    if not cached:
        console.print(f"[red]✗[/] ABI not cached. Run: evm-abi fetch {address} --chain {chain}")
        sys.exit(1)

    if as_json:
        items = []
        source = cached.events if events else cached.functions
        for e in source:
            items.append(e.__dict__)
        click.echo(json.dumps(items, indent=2, default=str))
        return

    if events:
        table = Table(title=f"Events — {cached.address} (chain {cached.chain_id})")
        table.add_column("Name", style="cyan")
        table.add_column("Topic0", style="yellow")
        table.add_column("Inputs")
        for ev in cached.events:
            inp = ", ".join(f"{i['name']}:{i['type']}{'*' if i.get('indexed') else ''}" for i in ev.inputs)
            table.add_row(ev.name, ev.topic0[:18] + "…", inp)
    else:
        table = Table(title=f"Functions — {cached.address} (chain {cached.chain_id})")
        table.add_column("Name", style="cyan")
        table.add_column("Selector", style="yellow")
        table.add_column("Mutability")
        table.add_column("Inputs")
        table.add_column("Outputs")
        for fn in cached.functions:
            inp = ", ".join(f"{i['name']}:{i['type']}" for i in fn.inputs)
            out = ", ".join(f"{o['name']}:{o['type']}" for o in fn.outputs)
            table.add_row(fn.name, fn.selector, fn.state_mutability, inp, out)

    console.print(table)


@cli.command()
@click.argument("calldata")
@click.option("--address", help="Contract address for ABI lookup")
@click.option("--chain", default=1, type=int, help="Chain ID")
@click.option("--abi", "abi_file", type=click.Path(exists=True), help="ABI JSON file")
def decode(calldata, address, chain, abi_file):
    """Decode calldata using ABI."""
    if abi_file:
        abi = json.loads(Path(abi_file).read_text())
    elif address:
        cached = cache.get_cached(chain, address)
        if not cached:
            console.print(f"[red]✗[/] ABI not cached. Run: evm-abi fetch {address} --chain {chain}")
            sys.exit(1)
        abi = cached.abi
    else:
        # Just show selector
        sel = decoder.decode_selector(calldata)
        console.print(f"Selector: {sel}")
        return

    cd = calldata if calldata.startswith("0x") else "0x" + calldata
    entry, decoded = decoder.decode_function_call(abi, cd)
    parts = ", ".join(f"{i['name']}={v}" for i, v in zip(entry.inputs, decoded))
    console.print(f"[cyan]{entry.name}[/]({parts})")


@cli.command()
@click.argument("address")
@click.argument("function_name")
@click.argument("args", nargs=-1)
@click.option("--chain", default=1, type=int, help="Chain ID")
def encode(address, function_name, args, chain):
    """Encode a function call."""
    cached = cache.get_cached(chain, address)
    if not cached:
        console.print(f"[red]✗[/] ABI not cached. Run: evm-abi fetch {address} --chain {chain}")
        sys.exit(1)

    try:
        # Auto-parse args: try int, then hex, else string
        parsed = []
        for a in args:
            if a.startswith("0x"):
                parsed.append(a)
            elif a.isdigit():
                parsed.append(int(a))
            else:
                parsed.append(a)

        calldata = encoder.encode_function_call(cached.abi, function_name, parsed)
        console.print(f"0x{calldata.hex()}")
    except Exception as e:
        console.print(f"[red]✗[/] {e}")
        sys.exit(1)


@cli.command()
@click.argument("signature")
def selector(signature):
    """Compute 4-byte selector from signature."""
    sel = selectors.compute_selector(signature)
    console.print(f"{sel}")


@cli.group()
def cache_cmd():
    """Cache management."""


# Register as 'cache' subcommand
cli.add_command(cache_cmd, "cache")


@cache_cmd.command("list")
def cache_list():
    """List cached ABIs."""
    entries = cache.list_cached()
    if not entries:
        console.print("[dim]Cache is empty[/]")
        return

    table = Table(title="Cached ABIs")
    table.add_column("Chain ID")
    table.add_column("Address", style="cyan")
    table.add_column("Source")
    table.add_column("Fetched At")

    import datetime
    for e in entries:
        ts = datetime.datetime.fromtimestamp(e["fetched_at"]).isoformat() if e["fetched_at"] else "—"
        table.add_row(str(e["chain_id"]), e["address"], e["source"], ts)

    console.print(table)


@cache_cmd.command("clear")
@click.option("--chain", type=int, help="Chain ID to clear")
@click.option("--address", help="Specific address to clear")
def cache_clear(chain, address):
    """Clear cached ABIs."""
    removed = cache.clear_cache(chain_id=chain, address=address)
    console.print(f"[green]✓[/] Removed {removed} cached entries")


if __name__ == "__main__":
    cli()
