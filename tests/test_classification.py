from __future__ import annotations

import pytest

from mcp_interop_lab.classification import classify_exception, classify_http_status, sanitize_error
from mcp_interop_lab.models import (
    AccessStatus,
    Confidence,
    ProtocolStatus,
    ReachabilityStatus,
)


@pytest.mark.parametrize(
    ("status", "access", "protocol"),
    [
        (401, AccessStatus.AUTH_REQUIRED, ProtocolStatus.UNKNOWN),
        (403, AccessStatus.AUTH_REQUIRED, ProtocolStatus.UNKNOWN),
        (402, AccessStatus.PAYMENT_REQUIRED, ProtocolStatus.UNKNOWN),
        (407, AccessStatus.PROXY_AUTH_REQUIRED, ProtocolStatus.UNKNOWN),
        (429, AccessStatus.RATE_LIMITED, ProtocolStatus.UNKNOWN),
        (503, AccessStatus.SERVER_ERROR, ProtocolStatus.UNKNOWN),
        (404, AccessStatus.OPEN, ProtocolStatus.NOT_MCP),
        (415, AccessStatus.OPEN, ProtocolStatus.NOT_MCP),
    ],
)
def test_http_statuses_remain_distinct(
    status: int, access: AccessStatus, protocol: ProtocolStatus
) -> None:
    values = classify_http_status(status)
    assert values["access"] is access
    assert values["protocol"] is protocol
    assert values["reachability"] is ReachabilityStatus.REACHABLE


def test_timeout_is_not_reported_as_server_down() -> None:
    values, observation = classify_exception(TimeoutError())
    assert values["reachability"] is ReachabilityStatus.TIMEOUT
    assert values["confidence"] is Confidence.CONFIRMED
    assert observation.category == "timeout"


def test_exception_groups_are_flattened_and_redacted() -> None:
    error = ExceptionGroup(
        "probe failed",
        [RuntimeError("Authorization: secret-value"), RuntimeError("Bearer abc.def.ghi")],
    )
    rendered = sanitize_error(error)
    assert "secret-value" not in rendered
    assert "abc.def.ghi" not in rendered
    assert rendered.count("<redacted>") == 2
