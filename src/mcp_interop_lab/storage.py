"""Small SQLite store for probe runs and catalog snapshots.

The store deliberately keeps the schema boring: one row for the run, child
rows for observations and catalog items.  This makes it useful from the CLI
and from tests without introducing an ORM or a migration framework.
"""

from __future__ import annotations

import hashlib
import json
import sqlite3
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Any

from mcp_interop_lab.models import CatalogItem, ProbeResult, Target

_ORDER_INSENSITIVE_ARRAY_KEYS = {"allOf", "anyOf", "enum", "oneOf", "required"}
_COMPARABLE_RUN = """
    reachability = 'reachable'
    AND protocol IN ('modern_2026', 'legacy_2025')
    AND access = 'open'
    AND contract = 'valid'
"""


class AmbiguousTargetError(ValueError):
    """Raised when one display name refers to multiple transport identities."""


def _semantic_value(value: Any, parent_key: str | None = None) -> Any:
    """Return a JSON-compatible value with object and list order normalized."""
    if isinstance(value, dict):
        return {
            str(key): _semantic_value(item, str(key))
            for key, item in sorted(value.items(), key=lambda pair: str(pair[0]))
        }
    if isinstance(value, list):
        normalized = [_semantic_value(item) for item in value]
        if parent_key in _ORDER_INSENSITIVE_ARRAY_KEYS:
            return sorted(
                normalized,
                key=lambda item: json.dumps(item, ensure_ascii=False, sort_keys=True),
            )
        return normalized
    return value


def canonical_json(value: Any) -> str:
    """Serialize a value using the catalog's order-insensitive representation."""
    return json.dumps(
        _semantic_value(value), ensure_ascii=False, sort_keys=True, separators=(",", ":")
    )


def fingerprint_for_data(data: dict[str, Any]) -> str:
    """Calculate one stable fingerprint for a catalog item's semantic content."""
    return hashlib.sha256(canonical_json(data).encode("utf-8")).hexdigest()


def _target_key(target: Target) -> str:
    payload = target.model_dump(mode="json", exclude={"name"})
    return canonical_json(payload)


@dataclass(frozen=True)
class SnapshotItem:
    kind: str
    name: str
    data: dict[str, Any]
    fingerprint: str


@dataclass(frozen=True)
class SnapshotRecord:
    run_id: int
    target_name: str
    target_key: str
    started_at: datetime
    protocol: str
    items: tuple[SnapshotItem, ...]

    def by_identity(self) -> dict[tuple[str, str], SnapshotItem]:
        return {(item.kind, item.name): item for item in self.items}


class SQLiteStorage:
    """Persist probe results and retrieve recent catalog snapshots."""

    def __init__(self, path: str | Path):
        self.path = Path(path)
        self._connection: sqlite3.Connection | None = None

    def __enter__(self) -> SQLiteStorage:
        self.open()
        return self

    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc: BaseException | None,
        tb: Any,
    ) -> None:
        self.close()

    def open(self) -> SQLiteStorage:
        if self._connection is None:
            self.path.parent.mkdir(parents=True, exist_ok=True)
            self._connection = sqlite3.connect(self.path)
            self._connection.row_factory = sqlite3.Row
            self._connection.execute("PRAGMA foreign_keys = ON")
            self._create_schema()
        return self

    def close(self) -> None:
        if self._connection is not None:
            self._connection.close()
            self._connection = None

    @property
    def connection(self) -> sqlite3.Connection:
        return self.open()._connection  # type: ignore[return-value]

    def _create_schema(self) -> None:
        self.connection.executescript(
            """
            CREATE TABLE IF NOT EXISTS probe_runs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                target_name TEXT NOT NULL,
                target_key TEXT NOT NULL,
                target_json TEXT NOT NULL,
                started_at TEXT NOT NULL,
                duration_ms REAL NOT NULL,
                probe_version TEXT NOT NULL,
                sdk_version TEXT NOT NULL,
                reachability TEXT NOT NULL,
                protocol TEXT NOT NULL,
                access TEXT NOT NULL,
                contract TEXT NOT NULL,
                integration TEXT NOT NULL,
                confidence TEXT NOT NULL,
                protocol_version TEXT,
                server_info_json TEXT,
                capabilities_json TEXT NOT NULL,
                error TEXT
            );
            CREATE INDEX IF NOT EXISTS idx_probe_runs_target
                ON probe_runs(target_key, started_at DESC, id DESC);
            CREATE TABLE IF NOT EXISTS observations (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                run_id INTEGER NOT NULL REFERENCES probe_runs(id) ON DELETE CASCADE,
                stage TEXT NOT NULL,
                category TEXT NOT NULL,
                message TEXT NOT NULL,
                status_code INTEGER
            );
            CREATE TABLE IF NOT EXISTS catalog_items (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                run_id INTEGER NOT NULL REFERENCES probe_runs(id) ON DELETE CASCADE,
                kind TEXT NOT NULL,
                name TEXT NOT NULL,
                data_json TEXT NOT NULL,
                fingerprint TEXT NOT NULL,
                UNIQUE(run_id, kind, name)
            );
            CREATE INDEX IF NOT EXISTS idx_catalog_items_run ON catalog_items(run_id);
            """
        )
        self.connection.commit()

    def save_probe(self, result: ProbeResult) -> int:
        """Save one result atomically and return its run id."""
        target_json = result.target.model_dump_json(exclude_none=True)
        target_key = _target_key(result.target)

        def dump_json(value: Any) -> str:
            return json.dumps(
                value,
                ensure_ascii=False,
                sort_keys=True,
                separators=(",", ":"),
            )

        with self.connection:
            cursor = self.connection.execute(
                """
                INSERT INTO probe_runs (
                    target_name, target_key, target_json, started_at, duration_ms,
                    probe_version, sdk_version, reachability, protocol, access,
                    contract, integration, confidence, protocol_version,
                    server_info_json, capabilities_json, error
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    result.target.name,
                    target_key,
                    target_json,
                    result.started_at.isoformat(),
                    result.duration_ms,
                    result.probe_version,
                    result.sdk_version,
                    result.reachability.value,
                    result.protocol.value,
                    result.access.value,
                    result.contract.value,
                    result.integration.value,
                    result.confidence.value,
                    result.protocol_version,
                    dump_json(result.server_info) if result.server_info is not None else None,
                    dump_json(result.capabilities),
                    result.error,
                ),
            )
            run_id = int(cursor.lastrowid)
            self.connection.executemany(
                """
                INSERT INTO observations (run_id, stage, category, message, status_code)
                VALUES (?, ?, ?, ?, ?)
                """,
                [
                    (run_id, item.stage, item.category, item.message, item.status_code)
                    for item in result.observations
                ],
            )
            catalog_rows = []
            for kind in ("tools", "resources", "prompts"):
                items: list[CatalogItem] = getattr(result.catalog, kind)
                for item in items:
                    data_json = canonical_json(item.data)
                    fingerprint = hashlib.sha256(data_json.encode("utf-8")).hexdigest()
                    catalog_rows.append((run_id, kind, item.name, data_json, fingerprint))
            self.connection.executemany(
                """
                INSERT INTO catalog_items (run_id, kind, name, data_json, fingerprint)
                VALUES (?, ?, ?, ?, ?)
                """,
                catalog_rows,
            )
        return run_id

    def recent_snapshots(
        self, target: Target | str, limit: int = 2
    ) -> list[SnapshotRecord]:
        """Return the newest snapshots for a target, newest first.

        A ``Target`` matches the full transport identity.  A string matches
        the human-readable target name, which is convenient for the CLI and
        for small scripts.
        """
        if limit < 1:
            return []
        if isinstance(target, Target):
            where, argument = "target_key = ?", _target_key(target)
        else:
            where, argument = "target_name = ?", target
        return self._snapshot_rows(where, argument, limit)

    def recent_catalog_snapshots(
        self, target: Target | str, limit: int = 2
    ) -> list[SnapshotRecord]:
        """Return only complete, comparable catalogs, newest first.

        Failed and gated runs remain in history but cannot imply that every
        catalog item was removed. A display name must resolve to exactly one
        transport identity so unrelated endpoints are never cross-compared.
        """
        if limit < 1:
            return []
        if isinstance(target, Target):
            target_key = _target_key(target)
        else:
            identities = self.connection.execute(
                f"""
                SELECT DISTINCT target_key FROM probe_runs
                WHERE target_name = ? AND {_COMPARABLE_RUN}
                """,
                (target,),
            ).fetchall()
            if len(identities) > 1:
                raise AmbiguousTargetError(
                    f"target name {target!r} refers to multiple endpoints; "
                    "use unique --name values when recording probes"
                )
            if not identities:
                return []
            target_key = identities[0]["target_key"]
        return self._snapshot_rows(
            f"target_key = ? AND {_COMPARABLE_RUN}",
            target_key,
            limit,
        )

    def _snapshot_rows(
        self,
        where: str,
        argument: str,
        limit: int,
    ) -> list[SnapshotRecord]:
        rows = self.connection.execute(
            f"""
            SELECT * FROM probe_runs WHERE {where}
            ORDER BY started_at DESC, id DESC LIMIT ?
            """,
            (argument, limit),
        ).fetchall()
        snapshots: list[SnapshotRecord] = []
        for row in rows:
            item_rows = self.connection.execute(
                """
                SELECT kind, name, data_json, fingerprint
                FROM catalog_items WHERE run_id = ? ORDER BY kind, name, id
                """,
                (row["id"],),
            ).fetchall()
            snapshots.append(
                SnapshotRecord(
                    run_id=row["id"],
                    target_name=row["target_name"],
                    target_key=row["target_key"],
                    started_at=datetime.fromisoformat(row["started_at"]),
                    protocol=row["protocol"],
                    items=tuple(
                        SnapshotItem(
                            kind=item["kind"],
                            name=item["name"],
                            data=json.loads(item["data_json"]),
                            fingerprint=item["fingerprint"],
                        )
                        for item in item_rows
                    ),
                )
            )
        return snapshots


__all__ = [
    "AmbiguousTargetError",
    "SQLiteStorage",
    "SnapshotItem",
    "SnapshotRecord",
    "canonical_json",
    "fingerprint_for_data",
]
