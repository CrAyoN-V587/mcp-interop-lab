from __future__ import annotations

import json
from datetime import UTC, datetime

from typer.testing import CliRunner

from mcp_interop_lab.cli import app
from mcp_interop_lab.models import (
    AccessStatus,
    CatalogItem,
    CatalogSnapshot,
    ContractStatus,
    ProbeResult,
    ProtocolStatus,
    ReachabilityStatus,
    Target,
    TransportKind,
)
from mcp_interop_lab.storage import SQLiteStorage


def stored_result(started_at: datetime, description: str) -> ProbeResult:
    return ProbeResult(
        target=Target(
            name="fixture",
            transport=TransportKind.STDIO,
            address="python",
            args=["fixture.py"],
        ),
        started_at=started_at,
        probe_version="test",
        sdk_version="test",
        reachability=ReachabilityStatus.REACHABLE,
        protocol=ProtocolStatus.MODERN_2026,
        access=AccessStatus.OPEN,
        contract=ContractStatus.VALID,
        catalog=CatalogSnapshot(
            tools=[
                CatalogItem(
                    kind="tools",
                    name="echo",
                    data={"name": "echo", "description": description},
                )
            ]
        ),
    )


def test_diff_command_reports_changed_catalog_and_nonzero_exit(tmp_path) -> None:
    database = tmp_path / "history.sqlite3"
    with SQLiteStorage(database) as store:
        store.save_probe(stored_result(datetime(2026, 1, 1, tzinfo=UTC), "old"))
        store.save_probe(stored_result(datetime(2026, 1, 2, tzinfo=UTC), "new"))

    result = CliRunner().invoke(
        app,
        ["diff", "fixture", "--database", str(database), "--format", "json"],
    )

    assert result.exit_code == 5
    payload = json.loads(result.stdout)
    assert payload["before_run_id"] == 1
    assert payload["after_run_id"] == 2
    assert [item["name"] for item in payload["changed"]] == ["echo"]


def test_diff_command_does_not_compare_same_name_across_endpoints(tmp_path) -> None:
    database = tmp_path / "history.sqlite3"
    first = stored_result(datetime(2026, 1, 1, tzinfo=UTC), "old")
    second = stored_result(datetime(2026, 1, 2, tzinfo=UTC), "new")
    second.target = second.target.model_copy(update={"address": "different-python"})
    with SQLiteStorage(database) as store:
        store.save_probe(first)
        store.save_probe(second)

    result = CliRunner().invoke(
        app,
        ["diff", "fixture", "--database", str(database), "--format", "json"],
    )

    assert result.exit_code == 2
    assert "multiple endpoints" in result.output


def test_diff_command_ignores_failed_run_between_valid_snapshots(tmp_path) -> None:
    database = tmp_path / "history.sqlite3"
    first = stored_result(datetime(2026, 1, 1, tzinfo=UTC), "old")
    failed = stored_result(datetime(2026, 1, 2, tzinfo=UTC), "ignored")
    failed = failed.model_copy(
        update={
            "reachability": ReachabilityStatus.TIMEOUT,
            "protocol": ProtocolStatus.UNKNOWN,
            "access": AccessStatus.UNKNOWN,
            "contract": ContractStatus.NOT_CHECKED,
            "catalog": CatalogSnapshot(),
        }
    )
    third = stored_result(datetime(2026, 1, 3, tzinfo=UTC), "new")
    with SQLiteStorage(database) as store:
        store.save_probe(first)
        store.save_probe(failed)
        store.save_probe(third)

    result = CliRunner().invoke(
        app,
        ["diff", "fixture", "--database", str(database), "--format", "json"],
    )

    assert result.exit_code == 5
    payload = json.loads(result.stdout)
    assert payload["before_run_id"] == 1
    assert payload["after_run_id"] == 3
