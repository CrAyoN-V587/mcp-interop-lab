from __future__ import annotations

from rich.console import Console
from rich.table import Table

from mcp_interop_lab.models import ProbeResult


def render_terminal(result: ProbeResult, console: Console | None = None) -> None:
    output = console or Console()
    table = Table(title=f"MCP Interop Lab — {result.target.name}", show_header=False)
    table.add_column("Layer", style="bold cyan")
    table.add_column("Status")
    table.add_row("target", f"{result.target.transport}: {result.target.address}")
    table.add_row("reachability", result.reachability.value)
    table.add_row("protocol", result.protocol.value)
    table.add_row("access", result.access.value)
    table.add_row("contract", result.contract.value)
    table.add_row("integration", result.integration.value)
    table.add_row("confidence", result.confidence.value)
    table.add_row("protocol version", result.protocol_version or "unknown")
    counts = ", ".join(f"{key}={value}" for key, value in result.catalog.counts.items())
    table.add_row("catalog", counts)
    table.add_row("duration", f"{result.duration_ms:.2f} ms")
    output.print(table)
    for observation in result.observations:
        output.print(f"[{observation.stage}] {observation.category}: {observation.message}")
