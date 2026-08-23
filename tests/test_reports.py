from __future__ import annotations

from datetime import UTC, datetime
from xml.etree import ElementTree

import pytest

from mcp_interop_lab.models import (
    AccessStatus,
    ContractStatus,
    ProbeResult,
    ProtocolStatus,
    ReachabilityStatus,
    Target,
    TransportKind,
)
from mcp_interop_lab.render import render_junit


def result_with(**changes: object) -> ProbeResult:
    values: dict[str, object] = {
        "target": Target(name="fixture", transport=TransportKind.HTTP, address="http://local/mcp"),
        "started_at": datetime.now(UTC),
        "probe_version": "test",
        "sdk_version": "test",
        "reachability": ReachabilityStatus.REACHABLE,
        "protocol": ProtocolStatus.MODERN_2026,
        "access": AccessStatus.OPEN,
        "contract": ContractStatus.VALID,
    }
    values.update(changes)
    return ProbeResult(**values)


@pytest.mark.parametrize(
    ("changes", "failures", "skipped", "child"),
    [
        ({}, "0", "0", None),
        (
            {"access": AccessStatus.AUTH_REQUIRED, "protocol": ProtocolStatus.UNKNOWN},
            "0",
            "1",
            "skipped",
        ),
        (
            {"protocol": ProtocolStatus.NOT_MCP, "error": "not <MCP>"},
            "1",
            "0",
            "failure",
        ),
    ],
)
def test_junit_represents_healthy_gated_and_failed_results(
    changes: dict[str, object], failures: str, skipped: str, child: str | None
) -> None:
    root = ElementTree.fromstring(render_junit(result_with(**changes)))
    assert root.attrib["failures"] == failures
    assert root.attrib["skipped"] == skipped
    case = root.find("testcase")
    assert case is not None
    if child is None:
        assert case.find("failure") is None
        assert case.find("skipped") is None
    else:
        assert case.find(child) is not None
    assert case.findtext("system-out")
