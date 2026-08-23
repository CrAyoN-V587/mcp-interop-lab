from __future__ import annotations

import asyncio
import json
import shutil
from pathlib import Path
from typing import Annotated

import typer

from mcp_interop_lab import __version__
from mcp_interop_lab.diff import semantic_diff
from mcp_interop_lab.models import DiffOutputFormat, OutputFormat, Target, TransportKind
from mcp_interop_lab.probe import probe_target
from mcp_interop_lab.render import (
    diff_as_dict,
    render_diff_terminal,
    render_junit,
    render_terminal,
)
from mcp_interop_lab.storage import AmbiguousTargetError, SQLiteStorage

_ARTIFACT_MARKER = ".mcp-interop-lab-artifacts"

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


def _mark_generated_artifact(path: Path) -> None:
    """Mark the nearest artifacts directory as owned by this CLI."""
    for parent in path.resolve().parents:
        if parent.name == "artifacts":
            (parent / _ARTIFACT_MARKER).touch(exist_ok=True)
            return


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
        typer.Option("--format", help="terminal, json, or junit"),
    ] = OutputFormat.TERMINAL,
    output: Annotated[
        Path | None,
        typer.Option("--output", help="Write the selected output to a file"),
    ] = None,
    database: Annotated[
        Path | None,
        typer.Option("--database", help="Persist this run for later semantic diff"),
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
    if database:
        with SQLiteStorage(database) as store:
            store.save_probe(probe_result)
        _mark_generated_artifact(database)
    if output_format is OutputFormat.JSON:
        rendered = probe_result.model_dump_json(indent=2)
    elif output_format is OutputFormat.JUNIT:
        rendered = render_junit(probe_result)
    else:
        rendered = None
    if rendered is not None:
        if output:
            output.parent.mkdir(parents=True, exist_ok=True)
            output.write_text(rendered.rstrip() + "\n", encoding="utf-8")
            _mark_generated_artifact(output)
        else:
            typer.echo(rendered)
    else:
        if output:
            raise typer.BadParameter("--output requires --format json or junit")
        render_terminal(probe_result)
    raise typer.Exit(probe_result.exit_code())


@app.command("diff")
def diff_command(
    target_name: Annotated[str, typer.Argument(help="Target name stored by check --database")],
    database: Annotated[
        Path,
        typer.Option("--database", help="SQLite history database"),
    ] = Path("artifacts/history.sqlite3"),
    output_format: Annotated[
        DiffOutputFormat,
        typer.Option("--format", help="terminal or json"),
    ] = DiffOutputFormat.TERMINAL,
    output: Annotated[
        Path | None,
        typer.Option("--output", help="Write JSON output to a file"),
    ] = None,
) -> None:
    """Compare the two newest catalog snapshots for one target name."""
    try:
        with SQLiteStorage(database) as store:
            snapshots = store.recent_catalog_snapshots(target_name, limit=2)
    except AmbiguousTargetError as exc:
        raise typer.BadParameter(str(exc)) from exc
    if len(snapshots) < 2:
        raise typer.BadParameter(
            f"target {target_name!r} needs at least two comparable catalog snapshots"
        )
    comparison = semantic_diff(snapshots[1], snapshots[0])
    if output_format is DiffOutputFormat.JSON:
        payload = {
            "target": target_name,
            "before_run_id": snapshots[1].run_id,
            "after_run_id": snapshots[0].run_id,
            **diff_as_dict(comparison),
        }
        rendered = json.dumps(payload, ensure_ascii=False, indent=2)
        if output:
            output.parent.mkdir(parents=True, exist_ok=True)
            output.write_text(rendered + "\n", encoding="utf-8")
            _mark_generated_artifact(output)
        else:
            typer.echo(rendered)
    else:
        if output:
            raise typer.BadParameter("--output currently requires --format json")
        render_diff_terminal(comparison)
    raise typer.Exit(0 if comparison.is_empty else 5)


@app.command()
def clean(
    artifacts_dir: Annotated[
        Path,
        typer.Option("--artifacts-dir", help="Generated artifacts directory to remove"),
    ] = Path("artifacts"),
) -> None:
    """Remove an artifacts directory previously marked by this CLI."""
    if artifacts_dir.exists():
        marker = artifacts_dir / _ARTIFACT_MARKER
        if not marker.is_file():
            raise typer.BadParameter(
                f"refusing to remove unmarked directory: {artifacts_dir}"
            )
        shutil.rmtree(artifacts_dir)
        typer.echo(f"Removed {artifacts_dir}")
    else:
        typer.echo(f"Nothing to clean: {artifacts_dir}")


@app.command()
def version() -> None:
    """Print the probe version."""
    typer.echo(__version__)
