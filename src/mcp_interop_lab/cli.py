from __future__ import annotations

import asyncio
import shutil
from pathlib import Path
from typing import Annotated

import typer

from mcp_interop_lab import __version__
from mcp_interop_lab.models import OutputFormat, Target, TransportKind
from mcp_interop_lab.probe import probe_target
from mcp_interop_lab.render import render_terminal

app = typer.Typer(
    name="mcp-lab",
    help="Read-only MCP protocol diagnostics and catalog snapshots.",
    no_args_is_help=True,
)


def _transport_from(value: str, requested: str) -> TransportKind:
    if requested == "auto":
        if value.startswith(("http://", "https://")):
            return TransportKind.HTTP
        return TransportKind.STDIO
    return TransportKind(requested)


@app.command()
def check(
    target: Annotated[str, typer.Argument(help="HTTP URL or stdio executable")],
    transport: Annotated[
        str,
        typer.Option("--transport", help="auto, http, or stdio"),
    ] = "auto",
    arg: Annotated[
        list[str] | None,
        typer.Option("--arg", help="Repeat for each stdio command argument"),
    ] = None,
    name: Annotated[str | None, typer.Option("--name", help="Display name")] = None,
    timeout: Annotated[
        float,
        typer.Option("--timeout", min=0.1, help="Whole-probe timeout in seconds"),
    ] = 10.0,
    output_format: Annotated[
        OutputFormat,
        typer.Option("--format", help="terminal or json"),
    ] = OutputFormat.TERMINAL,
    output: Annotated[
        Path | None,
        typer.Option("--output", help="Write the selected output to a file"),
    ] = None,
    cwd: Annotated[Path | None, typer.Option("--cwd", help="stdio working directory")] = None,
) -> None:
    """Probe one target without calling business tools."""
    if transport not in {"auto", "http", "stdio"}:
        raise typer.BadParameter("transport must be auto, http, or stdio")
    kind = _transport_from(target, transport)
    if kind is TransportKind.HTTP and arg:
        raise typer.BadParameter("--arg is only valid for stdio targets")
    probe_result = asyncio.run(
        probe_target(
            Target(
                name=name or target,
                transport=kind,
                address=target,
                args=arg or [],
                cwd=str(cwd) if cwd else None,
            ),
            timeout_seconds=timeout,
        )
    )
    if output_format is OutputFormat.JSON:
        rendered = probe_result.model_dump_json(indent=2)
        if output:
            output.parent.mkdir(parents=True, exist_ok=True)
            output.write_text(rendered + "\n", encoding="utf-8")
        else:
            typer.echo(rendered)
    else:
        if output:
            raise typer.BadParameter("--output currently requires --format json")
        render_terminal(probe_result)
    raise typer.Exit(probe_result.exit_code())


@app.command()
def clean() -> None:
    """Remove this project's generated reports and local database artifacts."""
    artifacts = Path("artifacts")
    if artifacts.exists():
        shutil.rmtree(artifacts)
        typer.echo(f"Removed {artifacts}")
    else:
        typer.echo(f"Nothing to clean: {artifacts}")


@app.command()
def version() -> None:
    """Print the probe version."""
    typer.echo(__version__)
