from __future__ import annotations

import os
import sys
import time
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


def process_exists(process_id: int) -> bool:
    try:
        os.kill(process_id, 0)
    except OSError:
        return False
    return True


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


@pytest.mark.asyncio
async def test_legacy_stdio_fixture_falls_back_from_discover_to_initialize(tmp_path) -> None:
    fixture = Path(__file__).parent / "fixtures" / "legacy_stdio_server.py"
    trace = tmp_path / "legacy-methods.txt"
    result = await probe_target(
        Target(
            name="legacy-stdio",
            transport=TransportKind.STDIO,
            address=sys.executable,
            args=[str(fixture), str(trace)],
        ),
        timeout_seconds=10,
    )

    assert result.reachability is ReachabilityStatus.REACHABLE, result.error
    assert result.protocol is ProtocolStatus.LEGACY_2025
    assert result.protocol_version == "2025-11-25"
    assert result.access is AccessStatus.OPEN
    assert result.contract is ContractStatus.VALID
    assert [tool.name for tool in result.catalog.tools] == ["legacy_echo"]
    assert [resource.name for resource in result.catalog.resources] == ["legacy_status"]
    assert [prompt.name for prompt in result.catalog.prompts] == ["legacy_greeting"]
    methods = trace.read_text(encoding="utf-8").splitlines()
    assert methods == [
        "server/discover",
        "initialize",
        "notifications/initialized",
        "tools/list",
        "resources/list",
        "prompts/list",
    ]


@pytest.mark.asyncio
async def test_stdio_timeout_reaps_child_process(tmp_path) -> None:
    fixture = Path(__file__).parent / "fixtures" / "hanging_stdio_server.py"
    pid_file = tmp_path / "fixture.pid"
    result = await probe_target(
        Target(
            name="hanging-stdio",
            transport=TransportKind.STDIO,
            address=sys.executable,
            args=[str(fixture), str(pid_file)],
        ),
        timeout_seconds=2,
    )

    assert result.reachability is ReachabilityStatus.TIMEOUT, result.error
    assert pid_file.is_file(), "stdio fixture did not start before the probe timeout"
    process_id = int(pid_file.read_text(encoding="utf-8"))
    deadline = time.monotonic() + 3
    while process_exists(process_id) and time.monotonic() < deadline:
        time.sleep(0.05)
    assert not process_exists(process_id), f"stdio fixture process {process_id} was not reaped"
