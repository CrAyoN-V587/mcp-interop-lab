from __future__ import annotations

import asyncio
import json
import re
import socket
import ssl
from collections.abc import Iterable
from typing import Any

import httpx2
from pydantic import ValidationError

from mcp_interop_lab.models import (
    AccessStatus,
    Confidence,
    ContractStatus,
    Observation,
    ProtocolStatus,
    ReachabilityStatus,
)

_HTTP_STATUS_RE = re.compile(r"(?:HTTP(?: status)?|status code)\D{0,8}(\d{3})", re.IGNORECASE)
_BEARER_RE = re.compile(r"(?i)(bearer\s+)[A-Za-z0-9._~+/=-]+")
_AUTH_HEADER_RE = re.compile(r"(?i)(authorization\s*[:=]\s*)[^,\s]+")


def flatten_exceptions(error: BaseException) -> Iterable[BaseException]:
    if isinstance(error, BaseExceptionGroup):
        for nested in error.exceptions:
            yield from flatten_exceptions(nested)
    else:
        yield error


def sanitize_error(error: BaseException, limit: int = 600) -> str:
    parts = [f"{type(item).__name__}: {item}" for item in flatten_exceptions(error)]
    value = " | ".join(parts)
    value = _BEARER_RE.sub(r"\1<redacted>", value)
    value = _AUTH_HEADER_RE.sub(r"\1<redacted>", value)
    return value[:limit]


def find_http_status(error: BaseException) -> int | None:
    for item in flatten_exceptions(error):
        if isinstance(item, httpx2.HTTPStatusError):
            return item.response.status_code
        match = _HTTP_STATUS_RE.search(str(item))
        if match:
            return int(match.group(1))
    return None


def classify_http_status(status_code: int) -> dict[str, Any]:
    common = {
        "reachability": ReachabilityStatus.REACHABLE,
        "protocol": ProtocolStatus.UNKNOWN,
        "contract": ContractStatus.NOT_CHECKED,
    }
    if status_code in {401, 403}:
        return {**common, "access": AccessStatus.AUTH_REQUIRED, "confidence": Confidence.PROBABLE}
    if status_code == 402:
        return {
            **common,
            "access": AccessStatus.PAYMENT_REQUIRED,
            "confidence": Confidence.PROBABLE,
        }
    if status_code == 407:
        return {
            **common,
            "access": AccessStatus.PROXY_AUTH_REQUIRED,
            "confidence": Confidence.PROBABLE,
        }
    if status_code == 429:
        return {**common, "access": AccessStatus.RATE_LIMITED, "confidence": Confidence.CONFIRMED}
    if status_code >= 500:
        return {**common, "access": AccessStatus.SERVER_ERROR, "confidence": Confidence.UNKNOWN}
    if status_code in {404, 405, 406, 415}:
        return {
            **common,
            "access": AccessStatus.OPEN,
            "protocol": ProtocolStatus.NOT_MCP,
            "confidence": Confidence.PROBABLE,
        }
    return {**common, "access": AccessStatus.UNKNOWN, "confidence": Confidence.UNKNOWN}


def classify_observed_http(
    status_code: int,
    content_type: str | None,
    error: BaseException,
) -> tuple[dict[str, Any], Observation]:
    message = sanitize_error(error)
    media_type = (content_type or "").split(";", 1)[0].strip().lower()
    if 200 <= status_code < 300 and media_type not in {
        "application/json",
        "text/event-stream",
    }:
        values = {
            "reachability": ReachabilityStatus.REACHABLE,
            "protocol": ProtocolStatus.NOT_MCP,
            "access": AccessStatus.OPEN,
            "contract": ContractStatus.NOT_CHECKED,
            "confidence": Confidence.CONFIRMED,
        }
        category = "unexpected_content_type"
    else:
        values = classify_http_status(status_code)
        category = f"http_{status_code}"
    return values, Observation(
        stage="connect",
        category=category,
        message=message,
        status_code=status_code,
    )


def classify_exception(error: BaseException) -> tuple[dict[str, Any], Observation]:
    status_code = find_http_status(error)
    message = sanitize_error(error)
    if status_code is not None:
        values = classify_http_status(status_code)
        return values, Observation(
            stage="connect",
            category=f"http_{status_code}",
            message=message,
            status_code=status_code,
        )

    items = list(flatten_exceptions(error))
    timeout_types = (TimeoutError, asyncio.TimeoutError, httpx2.TimeoutException)
    if any(isinstance(item, timeout_types) for item in items):
        return (
            {
                "reachability": ReachabilityStatus.TIMEOUT,
                "protocol": ProtocolStatus.UNKNOWN,
                "access": AccessStatus.UNKNOWN,
                "confidence": Confidence.CONFIRMED,
            },
            Observation(stage="connect", category="timeout", message=message),
        )
    if any(isinstance(item, (FileNotFoundError, BrokenPipeError)) for item in items):
        return (
            {
                "reachability": ReachabilityStatus.PROCESS_EXITED,
                "protocol": ProtocolStatus.UNKNOWN,
                "access": AccessStatus.UNKNOWN,
                "confidence": Confidence.CONFIRMED,
            },
            Observation(stage="transport", category="process_exited", message=message),
        )
    if any(isinstance(item, (ssl.SSLError, httpx2.UnsupportedProtocol)) for item in items):
        return (
            {
                "reachability": ReachabilityStatus.TLS_ERROR,
                "protocol": ProtocolStatus.UNKNOWN,
                "access": AccessStatus.UNKNOWN,
                "confidence": Confidence.CONFIRMED,
            },
            Observation(stage="transport", category="tls_error", message=message),
        )
    invalid_protocol_types = (json.JSONDecodeError, ValidationError, httpx2.RemoteProtocolError)
    if any(isinstance(item, invalid_protocol_types) for item in items):
        return (
            {
                "reachability": ReachabilityStatus.REACHABLE,
                "protocol": ProtocolStatus.INVALID_JSONRPC,
                "access": AccessStatus.OPEN,
                "confidence": Confidence.PROBABLE,
            },
            Observation(stage="protocol", category="invalid_jsonrpc", message=message),
        )
    if any(isinstance(item, ConnectionRefusedError) for item in items) or (
        "refused" in message.lower()
    ):
        return (
            {
                "reachability": ReachabilityStatus.CONNECTION_REFUSED,
                "protocol": ProtocolStatus.UNKNOWN,
                "access": AccessStatus.UNKNOWN,
                "confidence": Confidence.CONFIRMED,
            },
            Observation(stage="transport", category="connection_refused", message=message),
        )
    if any(isinstance(item, socket.gaierror) for item in items) or any(
        text in message.lower() for text in ("name resolution", "getaddrinfo", "nodename")
    ):
        return (
            {
                "reachability": ReachabilityStatus.DNS_ERROR,
                "protocol": ProtocolStatus.UNKNOWN,
                "access": AccessStatus.UNKNOWN,
                "confidence": Confidence.CONFIRMED,
            },
            Observation(stage="transport", category="dns_error", message=message),
        )
    if any(isinstance(item, httpx2.ConnectError) for item in items):
        return (
            {
                "reachability": ReachabilityStatus.CONNECTION_REFUSED,
                "protocol": ProtocolStatus.UNKNOWN,
                "access": AccessStatus.UNKNOWN,
                "confidence": Confidence.PROBABLE,
            },
            Observation(stage="transport", category="connect_error", message=message),
        )
    if "unsupported protocol version" in message.lower() or "-32022" in message:
        return (
            {
                "reachability": ReachabilityStatus.REACHABLE,
                "protocol": ProtocolStatus.VERSION_MISMATCH,
                "access": AccessStatus.OPEN,
                "confidence": Confidence.CONFIRMED,
            },
            Observation(stage="protocol", category="version_mismatch", message=message),
        )
    return (
        {
            "reachability": ReachabilityStatus.UNKNOWN,
            "protocol": ProtocolStatus.UNKNOWN,
            "access": AccessStatus.UNKNOWN,
            "confidence": Confidence.UNKNOWN,
        },
        Observation(stage="unknown", category="unknown", message=message),
    )
