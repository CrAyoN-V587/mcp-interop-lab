from __future__ import annotations

import sys
from datetime import UTC, datetime

import pytest
from pydantic import ValidationError

from mcp_interop_lab.config import (
    ConfigTarget,
    LabConfig,
    load_config,
    summarize_results,
)
from mcp_interop_lab.models import (
    AccessStatus,
    ContractStatus,
    ProbeResult,
    ProtocolStatus,
    ReachabilityStatus,
    Target,
    TransportKind,
)


def test_load_config_resolves_relative_cwd_from_config_directory(tmp_path):
    config_dir = tmp_path / "configs"
    config_dir.mkdir()
    path = config_dir / "targets.toml"
    path.write_text(
        """
version = 1

[[targets]]
name = "local"
transport = "stdio"
address = "python"
cwd = "fixtures"
timeout_seconds = 2
""",
        encoding="utf-8",
    )

    config, resolved = load_config(path)

    assert resolved == path.resolve()
    assert config.targets[0].to_target(resolved.parent).cwd == str(
        (config_dir / "fixtures").resolve()
    )
    assert config.targets[0].timeout_seconds == 2.0


def test_current_python_address_is_explicit_and_portable(tmp_path):
    configured = ConfigTarget(
        name="python-server",
        transport=TransportKind.STDIO,
        address="@python",
    )

    assert configured.to_target(tmp_path).address == sys.executable


def test_config_rejects_extra_fields_duplicate_names_and_non_positive_timeout():
    with pytest.raises(ValidationError, match="extra_forbidden"):
        ConfigTarget(
            name="x",
            transport=TransportKind.STDIO,
            address="python",
            unexpected=True,
        )

    with pytest.raises(ValidationError, match="target names must be unique"):
        LabConfig(
            version=1,
            targets=[
                {"name": "same", "transport": "stdio", "address": "python"},
                {"name": "same", "transport": "stdio", "address": "other"},
            ],
        )

    with pytest.raises(ValidationError, match="greater than 0"):
        ConfigTarget(
            name="x",
            transport=TransportKind.STDIO,
            address="python",
            timeout_seconds=0,
        )

    with pytest.raises(ValidationError, match="HTTP targets cannot define"):
        ConfigTarget(
            name="web",
            transport=TransportKind.HTTP,
            address="http://127.0.0.1/mcp",
            args=["not-valid-for-http"],
        )

    with pytest.raises(ValidationError, match="require an http:// or https://"):
        ConfigTarget(
            name="web",
            transport=TransportKind.HTTP,
            address="@python",
        )

    with pytest.raises(ValidationError, match="not an HTTP URL"):
        ConfigTarget(
            name="command",
            transport=TransportKind.STDIO,
            address="https://example.test/mcp",
        )


def test_config_rejects_unknown_root_key(tmp_path):
    path = tmp_path / "invalid.toml"
    path.write_text("version = 1\ntargets = []\nextra = true\n", encoding="utf-8")

    with pytest.raises(ValidationError, match="extra_forbidden"):
        load_config(path)


def _result(
    *,
    reachability: ReachabilityStatus = ReachabilityStatus.REACHABLE,
    protocol: ProtocolStatus = ProtocolStatus.MODERN_2026,
    access: AccessStatus = AccessStatus.OPEN,
    contract: ContractStatus = ContractStatus.VALID,
) -> ProbeResult:
    return ProbeResult(
        target=Target(name="fixture", transport=TransportKind.STDIO, address="python"),
        started_at=datetime.now(UTC),
        probe_version="test",
        sdk_version="test",
        reachability=reachability,
        protocol=protocol,
        access=access,
        contract=contract,
    )


def test_batch_summary_uses_most_severe_exit_code() -> None:
    healthy = _result()
    gated = _result(access=AccessStatus.AUTH_REQUIRED)
    unreachable = _result(
        reachability=ReachabilityStatus.TIMEOUT,
        protocol=ProtocolStatus.UNKNOWN,
        access=AccessStatus.UNKNOWN,
        contract=ContractStatus.NOT_CHECKED,
    )
    invalid = _result(protocol=ProtocolStatus.NOT_MCP)

    assert summarize_results([healthy, gated]).exit_code == 3
    assert summarize_results([healthy, gated, unreachable]).exit_code == 4
    summary = summarize_results([healthy, gated, unreachable, invalid])
    assert summary.exit_code == 5
    assert (summary.total, summary.healthy, summary.gated, summary.failed) == (4, 1, 1, 2)


def test_config_rejects_unsupported_version(tmp_path) -> None:
    path = tmp_path / "future.toml"
    path.write_text(
        'version = 2\n[[targets]]\nname = "x"\ntransport = "stdio"\naddress = "python"\n',
        encoding="utf-8",
    )

    with pytest.raises(ValidationError, match="Input should be 1"):
        load_config(path)
