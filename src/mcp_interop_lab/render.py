from __future__ import annotations

import json
from dataclasses import asdict
from xml.etree import ElementTree

from rich.console import Console
from rich.table import Table

from mcp_interop_lab.config import BatchRunResult
from mcp_interop_lab.diff import CatalogDiff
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


def render_diff_terminal(diff: CatalogDiff, console: Console | None = None) -> None:
    output = console or Console()
    table = Table(title="MCP catalog semantic diff")
    table.add_column("Change", style="bold cyan")
    table.add_column("Kind")
    table.add_column("Name")
    for label, changes in (
        ("added", diff.added),
        ("removed", diff.removed),
        ("changed", diff.changed),
    ):
        for change in changes:
            table.add_row(label, change.kind, change.name)
    if diff.is_empty:
        table.add_row("none", "-", "No semantic catalog changes")
    output.print(table)


def diff_as_dict(diff: CatalogDiff) -> dict[str, object]:
    return {
        "added": [asdict(change) for change in diff.added],
        "removed": [asdict(change) for change in diff.removed],
        "changed": [asdict(change) for change in diff.changed],
        "is_empty": diff.is_empty,
    }


def render_junit(result: ProbeResult) -> str:
    exit_code = result.exit_code()
    failed = exit_code in {4, 5}
    gated = exit_code == 3
    suite = ElementTree.Element(
        "testsuite",
        {
            "name": "mcp-interop-lab",
            "tests": "1",
            "failures": "1" if failed else "0",
            "skipped": "1" if gated else "0",
            "time": f"{result.duration_ms / 1000:.6f}",
        },
    )
    case = ElementTree.SubElement(
        suite,
        "testcase",
        {
            "classname": "mcp_interop_lab.probe",
            "name": result.target.name,
            "time": f"{result.duration_ms / 1000:.6f}",
        },
    )
    if failed:
        failure = ElementTree.SubElement(
            case,
            "failure",
            {
                "type": result.protocol.value,
                "message": result.error or "MCP probe failed",
            },
        )
        failure.text = result.error or "See system-out for structured evidence."
    elif gated:
        ElementTree.SubElement(
            case,
            "skipped",
            {"message": f"MCP endpoint is gated: {result.access.value}"},
        )
    system_out = ElementTree.SubElement(case, "system-out")
    system_out.text = json.dumps(result.model_dump(mode="json"), ensure_ascii=False)
    ElementTree.indent(suite)
    return ElementTree.tostring(suite, encoding="unicode") + "\n"


def render_batch_terminal(batch: BatchRunResult, console: Console | None = None) -> None:
    """Render each target followed by one aggregate summary."""
    output = console or Console()
    for result in batch.results:
        render_terminal(result, output)
    summary = Table(title="MCP Interop Lab — batch summary", show_header=False)
    summary.add_column("Metric", style="bold cyan")
    summary.add_column("Value")
    summary.add_row("total", str(batch.summary.total))
    summary.add_row("healthy", str(batch.summary.healthy))
    summary.add_row("gated", str(batch.summary.gated))
    summary.add_row("failed", str(batch.summary.failed))
    summary.add_row("exit code", str(batch.summary.exit_code))
    output.print(summary)


def render_batch_junit(batch: BatchRunResult) -> str:
    """Render one JUnit testcase per configured target."""
    failures = sum(result.exit_code() in {4, 5} for result in batch.results)
    skipped = sum(result.exit_code() == 3 for result in batch.results)
    suite = ElementTree.Element(
        "testsuite",
        {
            "name": "mcp-interop-lab",
            "tests": str(len(batch.results)),
            "failures": str(failures),
            "skipped": str(skipped),
            "time": f"{sum(result.duration_ms for result in batch.results) / 1000:.6f}",
        },
    )
    for result in batch.results:
        exit_code = result.exit_code()
        case = ElementTree.SubElement(
            suite,
            "testcase",
            {
                "classname": "mcp_interop_lab.run",
                "name": result.target.name,
                "time": f"{result.duration_ms / 1000:.6f}",
            },
        )
        if exit_code in {4, 5}:
            failure = ElementTree.SubElement(
                case,
                "failure",
                {"type": result.protocol.value, "message": result.error or "MCP probe failed"},
            )
            failure.text = result.error or "See system-out for structured evidence."
        elif exit_code == 3:
            ElementTree.SubElement(
                case,
                "skipped",
                {"message": f"MCP endpoint is gated: {result.access.value}"},
            )
        system_out = ElementTree.SubElement(case, "system-out")
        system_out.text = json.dumps(result.model_dump(mode="json"), ensure_ascii=False)
    ElementTree.indent(suite)
    return ElementTree.tostring(suite, encoding="unicode") + "\n"
