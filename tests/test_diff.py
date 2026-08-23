from mcp_interop_lab.diff import semantic_diff
from mcp_interop_lab.models import CatalogItem, CatalogSnapshot


def _snapshot(*items: tuple[str, str, dict]) -> CatalogSnapshot:
    grouped = {"tools": [], "resources": [], "prompts": []}
    for kind, name, data in items:
        grouped[kind].append(CatalogItem(kind=kind[:-1], name=name, data=data))
    return CatalogSnapshot(**grouped)


def test_diff_ignores_catalog_and_json_order():
    before = _snapshot(
        (
            "tools",
            "echo",
            {"required": ["b", "a"], "properties": {"b": 2, "a": 1}},
        ),
    )
    after = _snapshot(
        ("tools", "echo", {"properties": {"a": 1, "b": 2}, "required": ["a", "b"]}),
    )

    assert semantic_diff(before, after).is_empty


def test_diff_preserves_order_for_semantic_json_arrays():
    before = _snapshot(
        ("tools", "tuple", {"prefixItems": [{"type": "string"}, {"type": "integer"}]}),
    )
    after = _snapshot(
        ("tools", "tuple", {"prefixItems": [{"type": "integer"}, {"type": "string"}]}),
    )

    assert [(item.kind, item.name) for item in semantic_diff(before, after).changed] == [
        ("tools", "tuple")
    ]


def test_diff_reports_added_removed_and_changed():
    before = _snapshot(
        ("tools", "keep", {"description": "old"}),
        ("tools", "remove", {"description": "gone"}),
    )
    after = _snapshot(
        ("tools", "keep", {"description": "new"}),
        ("tools", "add", {"description": "fresh"}),
    )

    diff = semantic_diff(before, after)
    assert [(item.kind, item.name) for item in diff.added] == [("tools", "add")]
    assert [(item.kind, item.name) for item in diff.removed] == [("tools", "remove")]
    assert [(item.kind, item.name) for item in diff.changed] == [("tools", "keep")]
    assert diff.changed[0].before == {"description": "old"}
    assert diff.changed[0].after == {"description": "new"}
