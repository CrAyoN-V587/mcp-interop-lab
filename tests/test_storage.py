from datetime import UTC, datetime

import pytest

from mcp_interop_lab.models import (
    AccessStatus,
    CatalogItem,
    CatalogSnapshot,
    Confidence,
    ContractStatus,
    IntegrationStatus,
    Observation,
    ProbeResult,
    ProtocolStatus,
    ReachabilityStatus,
    Target,
    TransportKind,
)
from mcp_interop_lab.storage import AmbiguousTargetError, SQLiteStorage


def _result(name: str, started_at: datetime, tool_data: dict) -> ProbeResult:
    return ProbeResult(
        target=Target(
            name=name,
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
        integration=IntegrationStatus.NOT_CHECKED,
        confidence=Confidence.CONFIRMED,
        protocol_version="2026-07-28",
        observations=[Observation(stage="protocol", category="negotiated", message="ok")],
        catalog=CatalogSnapshot(tools=[CatalogItem(kind="tool", name="echo", data=tool_data)]),
    )


def test_save_probe_persists_run_observations_and_catalog(tmp_path):
    path = tmp_path / "history.sqlite3"
    result = _result(
        "fixture",
        datetime(2026, 1, 1, tzinfo=UTC),
        {"inputSchema": {"type": "object"}},
    )

    with SQLiteStorage(path) as store:
        run_id = store.save_probe(result)
        snapshots = store.recent_snapshots(result.target)
        assert run_id > 0
        assert len(snapshots) == 1
        assert snapshots[0].run_id == run_id
        assert snapshots[0].items[0].name == "echo"
        assert snapshots[0].items[0].fingerprint
        assert store.connection.execute("SELECT COUNT(*) FROM observations").fetchone()[0] == 1
        assert store.connection.execute("SELECT COUNT(*) FROM catalog_items").fetchone()[0] == 1


def test_recent_snapshots_are_newest_first_and_filter_target(tmp_path):
    path = tmp_path / "history.sqlite3"
    first = _result("fixture", datetime(2026, 1, 1, tzinfo=UTC), {"version": 1})
    second = _result("fixture", datetime(2026, 1, 2, tzinfo=UTC), {"version": 2})
    other = _result("other", datetime(2026, 1, 3, tzinfo=UTC), {"version": 3})

    with SQLiteStorage(path) as store:
        store.save_probe(first)
        store.save_probe(second)
        store.save_probe(other)
        snapshots = store.recent_snapshots("fixture")
        assert [item.run_id for item in snapshots] == [2, 1]
        assert snapshots[0].items[0].data == {"version": 2}
        assert store.recent_snapshots("missing") == []


def test_catalog_snapshots_skip_failed_runs(tmp_path):
    path = tmp_path / "history.sqlite3"
    first = _result("fixture", datetime(2026, 1, 1, tzinfo=UTC), {"version": 1})
    failed = _result("fixture", datetime(2026, 1, 2, tzinfo=UTC), {"version": 2})
    failed = failed.model_copy(
        update={
            "reachability": ReachabilityStatus.TIMEOUT,
            "protocol": ProtocolStatus.UNKNOWN,
            "access": AccessStatus.UNKNOWN,
            "contract": ContractStatus.NOT_CHECKED,
            "catalog": CatalogSnapshot(),
        }
    )
    third = _result("fixture", datetime(2026, 1, 3, tzinfo=UTC), {"version": 3})

    with SQLiteStorage(path) as store:
        first_id = store.save_probe(first)
        store.save_probe(failed)
        third_id = store.save_probe(third)
        snapshots = store.recent_catalog_snapshots("fixture")

    assert [item.run_id for item in snapshots] == [third_id, first_id]


def test_catalog_snapshots_reject_ambiguous_display_names(tmp_path):
    path = tmp_path / "history.sqlite3"
    first = _result("fixture", datetime(2026, 1, 1, tzinfo=UTC), {"version": 1})
    second = _result("fixture", datetime(2026, 1, 2, tzinfo=UTC), {"version": 2})
    second.target = second.target.model_copy(update={"address": "different-python"})

    with SQLiteStorage(path) as store:
        store.save_probe(first)
        store.save_probe(second)
        with pytest.raises(AmbiguousTargetError, match="multiple endpoints"):
            store.recent_catalog_snapshots("fixture")
