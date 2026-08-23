"""Order-insensitive semantic comparison for MCP catalog snapshots."""

from __future__ import annotations

from collections.abc import Iterable
from dataclasses import dataclass
from typing import Any

from mcp_interop_lab.models import CatalogSnapshot
from mcp_interop_lab.storage import SnapshotItem, SnapshotRecord, fingerprint_for_data


@dataclass(frozen=True)
class CatalogChange:
    kind: str
    name: str
    before: dict[str, Any] | None
    after: dict[str, Any] | None


@dataclass(frozen=True)
class CatalogDiff:
    added: tuple[CatalogChange, ...] = ()
    removed: tuple[CatalogChange, ...] = ()
    changed: tuple[CatalogChange, ...] = ()

    @property
    def is_empty(self) -> bool:
        return not (self.added or self.removed or self.changed)


def _items(snapshot: CatalogSnapshot | SnapshotRecord) -> Iterable[SnapshotItem]:
    if isinstance(snapshot, SnapshotRecord):
        return snapshot.items
    return (
        SnapshotItem(
            kind=kind,
            name=item.name,
            data=item.data,
            fingerprint=fingerprint_for_data(item.data),
        )
        for kind in ("tools", "resources", "prompts")
        for item in getattr(snapshot, kind)
    )


def semantic_diff(
    before: CatalogSnapshot | SnapshotRecord,
    after: CatalogSnapshot | SnapshotRecord,
) -> CatalogDiff:
    """Report catalog additions, removals and semantic content changes.

    Catalog ordering and JSON object key ordering are ignored.  Stored
    snapshots already carry fingerprints, so the comparison path does not
    re-hash their data.
    """
    previous = {(item.kind, item.name): item for item in _items(before)}
    current = {(item.kind, item.name): item for item in _items(after)}
    added: list[CatalogChange] = []
    removed: list[CatalogChange] = []
    changed: list[CatalogChange] = []
    for identity in sorted(current.keys() - previous.keys()):
        item = current[identity]
        added.append(CatalogChange(item.kind, item.name, None, item.data))
    for identity in sorted(previous.keys() - current.keys()):
        item = previous[identity]
        removed.append(CatalogChange(item.kind, item.name, item.data, None))
    for identity in sorted(previous.keys() & current.keys()):
        old, new = previous[identity], current[identity]
        if old.fingerprint != new.fingerprint:
            changed.append(CatalogChange(new.kind, new.name, old.data, new.data))
    return CatalogDiff(tuple(added), tuple(removed), tuple(changed))


__all__ = ["CatalogChange", "CatalogDiff", "semantic_diff"]
