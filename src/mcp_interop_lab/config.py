"""Strict TOML configuration and batch-run result models."""

from __future__ import annotations

import sys
import tomllib
from pathlib import Path
from typing import Literal

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    ValidationError,
    field_validator,
    model_validator,
)

from mcp_interop_lab.models import ProbeResult, Target, TransportKind


class ConfigTarget(BaseModel):
    """One target declared in a versioned TOML config file."""

    model_config = ConfigDict(extra="forbid", strict=True, str_strip_whitespace=True)

    name: str = Field(min_length=1)
    transport: TransportKind
    address: str = Field(min_length=1)
    args: list[str] = Field(default_factory=list)
    cwd: str | None = None
    timeout_seconds: float = Field(default=10.0, gt=0)

    @field_validator("transport", mode="before")
    @classmethod
    def parse_transport(cls, value: object) -> TransportKind:
        if isinstance(value, TransportKind):
            return value
        if isinstance(value, str):
            return TransportKind(value)
        raise ValueError("transport must be 'http' or 'stdio'")

    @model_validator(mode="after")
    def validate_transport_fields(self) -> ConfigTarget:
        is_http_address = self.address.lower().startswith(("http://", "https://"))
        if self.transport is TransportKind.HTTP:
            if not is_http_address:
                raise ValueError("HTTP targets require an http:// or https:// address")
            if self.args or self.cwd is not None:
                raise ValueError("HTTP targets cannot define args or cwd")
        elif is_http_address:
            raise ValueError("stdio targets require a command, not an HTTP URL")
        return self

    def to_target(self, config_dir: Path) -> Target:
        cwd = self.cwd
        if cwd is not None:
            cwd_path = Path(cwd)
            if not cwd_path.is_absolute():
                cwd = str((config_dir / cwd_path).resolve())
        return Target(
            name=self.name,
            transport=self.transport,
            address=sys.executable if self.address == "@python" else self.address,
            args=list(self.args),
            cwd=cwd,
        )


class LabConfig(BaseModel):
    """Root TOML document for mcp-lab run."""

    model_config = ConfigDict(extra="forbid", strict=True)

    version: Literal[1]
    targets: list[ConfigTarget] = Field(min_length=1)

    @model_validator(mode="after")
    def validate_unique_names(self) -> LabConfig:
        names = [target.name for target in self.targets]
        if len(names) != len(set(names)):
            duplicates = sorted({name for name in names if names.count(name) > 1})
            raise ValueError(f"target names must be unique: {', '.join(duplicates)}")
        return self


def load_config(path: str | Path) -> tuple[LabConfig, Path]:
    """Load and validate a TOML config, returning its resolved path as well."""
    config_path = Path(path).expanduser().resolve()
    with config_path.open("rb") as stream:
        raw = tomllib.load(stream)
    return LabConfig.model_validate(raw), config_path


class RunSummary(BaseModel):
    """Aggregate counts and the automation exit code for one batch."""

    model_config = ConfigDict(strict=True, extra="forbid")

    total: int = Field(ge=0)
    healthy: int = Field(ge=0)
    gated: int = Field(ge=0)
    failed: int = Field(ge=0)
    exit_code: Literal[0, 3, 4, 5]


class BatchRunResult(BaseModel):
    """Serializable result of a sequential multi-target run."""

    model_config = ConfigDict(strict=True, extra="forbid")

    config: str
    summary: RunSummary
    results: list[ProbeResult]


def summarize_results(results: list[ProbeResult]) -> RunSummary:
    codes = [result.exit_code() for result in results]
    healthy = sum(code == 0 for code in codes)
    gated = sum(code == 3 for code in codes)
    failed = sum(code in {4, 5} for code in codes)
    exit_code = 5 if 5 in codes else 4 if 4 in codes else 3 if 3 in codes else 0
    return RunSummary(
        total=len(results),
        healthy=healthy,
        gated=gated,
        failed=failed,
        exit_code=exit_code,
    )


__all__ = [
    "BatchRunResult",
    "ConfigTarget",
    "LabConfig",
    "RunSummary",
    "ValidationError",
    "load_config",
    "summarize_results",
]
