from datetime import UTC, datetime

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


def make_result(**changes: object) -> ProbeResult:
    values: dict[str, object] = {
        "target": Target(name="fixture", transport=TransportKind.HTTP, address="http://localhost/mcp"),
        "started_at": datetime.now(UTC),
        "probe_version": "test",
        "sdk_version": "test",
    }
    values.update(changes)
    return ProbeResult(**values)


@pytest.mark.parametrize(
    ("changes", "expected"),
    [
        (
            {
                "reachability": ReachabilityStatus.REACHABLE,
                "protocol": ProtocolStatus.MODERN_2026,
                "access": AccessStatus.OPEN,
                "contract": ContractStatus.VALID,
            },
            0,
        ),
        ({"access": AccessStatus.AUTH_REQUIRED}, 3),
        ({"reachability": ReachabilityStatus.TIMEOUT}, 4),
        (
            {
                "reachability": ReachabilityStatus.REACHABLE,
                "protocol": ProtocolStatus.NOT_MCP,
                "access": AccessStatus.OPEN,
            },
            5,
        ),
    ],
)
def test_exit_codes(changes: dict[str, object], expected: int) -> None:
    assert make_result(**changes).exit_code() == expected
