from __future__ import annotations

import sys
from pathlib import Path

import pytest

from mcp_interop_lab.models import (
    AccessStatus,
    ContractStatus,
    ProtocolStatus,
    ReachabilityStatus,
    Target,
    TransportKind,
)
from mcp_interop_lab.probe import probe_target


@pytest.mark.asyncio
async def test_real_stdio_fixture_negotiates_and_lists_without_calling_tools() -> None:
    fixture = Path(__file__).parent / "fixtures" / "healthy_stdio_server.py"
    result = await probe_target(
        Target(
            name="healthy-stdio",
            transport=TransportKind.STDIO,
            address=sys.executable,
            args=[str(fixture)],
        ),
        timeout_seconds=10,
    )

    assert result.reachability is ReachabilityStatus.REACHABLE, result.error
    assert result.protocol is ProtocolStatus.MODERN_2026
    assert result.access is AccessStatus.OPEN
    assert result.contract is ContractStatus.VALID
    assert [tool.name for tool in result.catalog.tools] == ["echo"]
    assert [resource.name for resource in result.catalog.resources] == ["status"]
    assert [prompt.name for prompt in result.catalog.prompts] == ["greeting"]
    assert all(observation.category != "tools_called" for observation in result.observations)
