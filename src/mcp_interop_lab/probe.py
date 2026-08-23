from __future__ import annotations

import asyncio
import importlib.metadata
import time
from collections.abc import Awaitable, Callable
from contextlib import asynccontextmanager
from datetime import UTC, datetime
from typing import Any

import httpx2
from mcp import Client, StdioServerParameters
from mcp.client.stdio import stdio_client
from mcp.client.streamable_http import streamable_http_client
from pydantic import BaseModel

from mcp_interop_lab import __version__
from mcp_interop_lab.classification import (
    classify_exception,
    classify_observed_http,
    sanitize_error,
)
from mcp_interop_lab.models import (
    AccessStatus,
    CatalogItem,
    Confidence,
    ContractStatus,
    Observation,
    ProbeResult,
    ProtocolStatus,
    ReachabilityStatus,
    Target,
    TransportKind,
)


def _dump_model(value: Any) -> dict[str, Any]:
    if isinstance(value, BaseModel):
        return value.model_dump(mode="json", by_alias=True, exclude_none=True)
    if isinstance(value, dict):
        return value
    return {"value": str(value)}


async def _all_pages(
    method: Callable[..., Awaitable[Any]], item_attribute: str
) -> list[Any]:
    items: list[Any] = []
    cursor: str | None = None
    while True:
        page = await method(cursor=cursor)
        items.extend(getattr(page, item_attribute))
        cursor = getattr(page, "next_cursor", None)
        if cursor is None:
            return items


def _catalog_item(kind: str, value: Any) -> CatalogItem:
    data = _dump_model(value)
    name = str(data.get("name") or data.get("uri") or "<unnamed>")
    return CatalogItem(kind=kind, name=name, data=data)


async def _collect_catalog(client: Client, result: ProbeResult) -> None:
    capabilities = client.server_capabilities
    listings = (
        ("tools", "tools", client.list_tools),
        ("resources", "resources", client.list_resources),
        ("prompts", "prompts", client.list_prompts),
    )
    failures = 0
    for capability_name, item_attribute, method in listings:
        if getattr(capabilities, capability_name, None) is None:
            continue
        try:
            values = await _all_pages(method, item_attribute)
            collection = getattr(result.catalog, item_attribute)
            collection.extend(_catalog_item(capability_name, value) for value in values)
            result.observations.append(
                Observation(
                    stage="catalog",
                    category=f"{capability_name}_listed",
                    message=f"Collected {len(values)} {capability_name} item(s).",
                )
            )
        except Exception as error:  # the other catalogs should still be observable
            failures += 1
            result.observations.append(
                Observation(
                    stage="catalog",
                    category="capability_mismatch",
                    message=f"{capability_name}: {sanitize_error(error)}",
                )
            )
    result.contract = (
        ContractStatus.CAPABILITY_MISMATCH if failures else ContractStatus.VALID
    )


def _transport_for(
    target: Target,
    timeout_seconds: float,
    http_observation: dict[str, Any],
) -> Any:
    if target.transport is TransportKind.HTTP:

        @asynccontextmanager
        async def observed_http_transport() -> Any:
            async def capture_response(response: httpx2.Response) -> None:
                http_observation["status_code"] = response.status_code
                http_observation["content_type"] = response.headers.get("content-type")

            async with httpx2.AsyncClient(
                timeout=timeout_seconds,
                event_hooks={"response": [capture_response]},
            ) as http_client, streamable_http_client(
                target.address,
                http_client=http_client,
            ) as streams:
                yield streams

        return observed_http_transport()
    parameters = StdioServerParameters(
        command=target.address,
        args=target.args,
        cwd=target.cwd,
    )
    return stdio_client(parameters)


async def probe_target(target: Target, timeout_seconds: float = 10.0) -> ProbeResult:
    started_wall = time.perf_counter()
    http_observation: dict[str, Any] = {}
    result = ProbeResult(
        target=target,
        started_at=datetime.now(UTC),
        probe_version=__version__,
        sdk_version=importlib.metadata.version("mcp"),
    )
    try:
        async with asyncio.timeout(timeout_seconds):
            async with Client(
                _transport_for(target, timeout_seconds, http_observation),
                read_timeout_seconds=timeout_seconds,
                mode="auto",
            ) as client:
                result.reachability = ReachabilityStatus.REACHABLE
                result.access = AccessStatus.OPEN
                result.protocol_version = client.protocol_version
                result.protocol = (
                    ProtocolStatus.MODERN_2026
                    if client.protocol_version.startswith("2026-")
                    else ProtocolStatus.LEGACY_2025
                )
                result.confidence = Confidence.CONFIRMED
                result.server_info = (
                    _dump_model(client.server_info) if client.server_info is not None else None
                )
                result.capabilities = _dump_model(client.server_capabilities)
                result.observations.append(
                    Observation(
                        stage="protocol",
                        category="negotiated",
                        message=f"Negotiated MCP {client.protocol_version}.",
                    )
                )
                await _collect_catalog(client, result)
    except Exception as error:
        observed_status = http_observation.get("status_code")
        observed_content_type = http_observation.get("content_type")
        media_type = (observed_content_type or "").split(";", 1)[0].strip().lower()
        supported_media = media_type in {"application/json", "text/event-stream"}
        if observed_status is not None and (
            not 200 <= observed_status < 300 or not supported_media
        ):
            values, observation = classify_observed_http(
                observed_status,
                observed_content_type,
                error,
            )
        else:
            values, observation = classify_exception(error)
            if (
                observed_status is not None
                and 200 <= observed_status < 300
                and values["reachability"] is ReachabilityStatus.UNKNOWN
            ):
                values = {
                    "reachability": ReachabilityStatus.REACHABLE,
                    "protocol": ProtocolStatus.INVALID_JSONRPC,
                    "access": AccessStatus.OPEN,
                    "confidence": Confidence.PROBABLE,
                }
                observation = Observation(
                    stage="protocol",
                    category="invalid_jsonrpc",
                    message=sanitize_error(error),
                )
            if observed_status is not None:
                result.observations.append(
                    Observation(
                        stage="http",
                        category=f"http_{observed_status}",
                        message=f"Observed Content-Type {observed_content_type or '<missing>'}.",
                        status_code=observed_status,
                    )
                )
        for key, value in values.items():
            setattr(result, key, value)
        result.observations.append(observation)
        result.error = sanitize_error(error)
    finally:
        result.duration_ms = round((time.perf_counter() - started_wall) * 1000, 2)
    return result
