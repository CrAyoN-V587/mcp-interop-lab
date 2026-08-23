from __future__ import annotations

from datetime import datetime
from enum import StrEnum
from typing import Any

from pydantic import BaseModel, Field


class TransportKind(StrEnum):
    HTTP = "http"
    STDIO = "stdio"


class ReachabilityStatus(StrEnum):
    UNKNOWN = "unknown"
    REACHABLE = "reachable"
    DNS_ERROR = "dns_error"
    CONNECTION_REFUSED = "connection_refused"
    TLS_ERROR = "tls_error"
    TIMEOUT = "timeout"
    PROCESS_EXITED = "process_exited"


class ProtocolStatus(StrEnum):
    UNKNOWN = "unknown"
    MODERN_2026 = "modern_2026"
    LEGACY_2025 = "legacy_2025"
    NOT_MCP = "not_mcp"
    INVALID_JSONRPC = "invalid_jsonrpc"
    VERSION_MISMATCH = "version_mismatch"


class AccessStatus(StrEnum):
    UNKNOWN = "unknown"
    OPEN = "open"
    AUTH_REQUIRED = "auth_required"
    PAYMENT_REQUIRED = "payment_required"
    PROXY_AUTH_REQUIRED = "proxy_auth_required"
    RATE_LIMITED = "rate_limited"
    SERVER_ERROR = "server_error"


class ContractStatus(StrEnum):
    NOT_CHECKED = "not_checked"
    VALID = "valid"
    CAPABILITY_MISMATCH = "capability_mismatch"
    SCHEMA_INVALID = "schema_invalid"
    DRIFTED = "drifted"


class IntegrationStatus(StrEnum):
    NOT_CHECKED = "not_checked"
    HOST_ONLY_FAILURE = "host_only_failure"
    CONSISTENT_FAILURE = "consistent_failure"


class Confidence(StrEnum):
    CONFIRMED = "confirmed"
    PROBABLE = "probable"
    UNKNOWN = "unknown"


class OutputFormat(StrEnum):
    TERMINAL = "terminal"
    JSON = "json"
    JUNIT = "junit"


class DiffOutputFormat(StrEnum):
    TERMINAL = "terminal"
    JSON = "json"


class Target(BaseModel):
    name: str
    transport: TransportKind
    address: str
    args: list[str] = Field(default_factory=list)
    cwd: str | None = None


class Observation(BaseModel):
    stage: str
    category: str
    message: str
    status_code: int | None = None


class CatalogItem(BaseModel):
    kind: str
    name: str
    data: dict[str, Any]


class CatalogSnapshot(BaseModel):
    tools: list[CatalogItem] = Field(default_factory=list)
    resources: list[CatalogItem] = Field(default_factory=list)
    prompts: list[CatalogItem] = Field(default_factory=list)

    @property
    def counts(self) -> dict[str, int]:
        return {
            "tools": len(self.tools),
            "resources": len(self.resources),
            "prompts": len(self.prompts),
        }


class ProbeResult(BaseModel):
    target: Target
    started_at: datetime
    duration_ms: float = 0
    probe_version: str
    sdk_version: str
    reachability: ReachabilityStatus = ReachabilityStatus.UNKNOWN
    protocol: ProtocolStatus = ProtocolStatus.UNKNOWN
    access: AccessStatus = AccessStatus.UNKNOWN
    contract: ContractStatus = ContractStatus.NOT_CHECKED
    integration: IntegrationStatus = IntegrationStatus.NOT_CHECKED
    confidence: Confidence = Confidence.UNKNOWN
    protocol_version: str | None = None
    server_info: dict[str, Any] | None = None
    capabilities: dict[str, Any] = Field(default_factory=dict)
    catalog: CatalogSnapshot = Field(default_factory=CatalogSnapshot)
    observations: list[Observation] = Field(default_factory=list)
    error: str | None = None

    def exit_code(self) -> int:
        if self.access in {
            AccessStatus.AUTH_REQUIRED,
            AccessStatus.PAYMENT_REQUIRED,
            AccessStatus.PROXY_AUTH_REQUIRED,
            AccessStatus.RATE_LIMITED,
        }:
            return 3
        if self.reachability not in {
            ReachabilityStatus.REACHABLE,
            ReachabilityStatus.UNKNOWN,
        } or self.access is AccessStatus.SERVER_ERROR:
            return 4
        if self.protocol in {
            ProtocolStatus.NOT_MCP,
            ProtocolStatus.INVALID_JSONRPC,
            ProtocolStatus.VERSION_MISMATCH,
        } or self.contract in {
            ContractStatus.CAPABILITY_MISMATCH,
            ContractStatus.SCHEMA_INVALID,
            ContractStatus.DRIFTED,
        }:
            return 5
        if self.protocol in {ProtocolStatus.MODERN_2026, ProtocolStatus.LEGACY_2025}:
            return 0
        return 4
