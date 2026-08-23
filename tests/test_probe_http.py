from __future__ import annotations

import socket
import subprocess
import sys
import threading
import time
from collections.abc import Iterator
from contextlib import contextmanager
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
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


class FaultHandler(BaseHTTPRequestHandler):
    def do_POST(self) -> None:  # noqa: N802 - required by BaseHTTPRequestHandler
        routes = {
            "/auth": 401,
            "/forbidden": 403,
            "/payment": 402,
            "/proxy-auth": 407,
            "/rate-limited": 429,
            "/server-error": 503,
            "/missing": 404,
        }
        if self.path == "/html":
            body = b"<html><body>not MCP</body></html>"
            self.send_response(200)
            self.send_header("Content-Type", "text/html")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
            return
        if self.path == "/bad-jsonrpc":
            body = b'{"hello":"world"}'
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
            return
        if self.path == "/hang-after-headers":
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", "100")
            self.end_headers()
            time.sleep(1)
            return
        status = routes.get(self.path, 404)
        self.send_response(status)
        if status == 401:
            self.send_header("WWW-Authenticate", 'Bearer realm="fixture"')
        if status == 407:
            self.send_header("Proxy-Authenticate", 'Basic realm="fixture"')
        self.send_header("Content-Length", "0")
        self.end_headers()

    def log_message(self, format: str, *args: object) -> None:
        return


@contextmanager
def fault_server() -> Iterator[str]:
    server = ThreadingHTTPServer(("127.0.0.1", 0), FaultHandler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        yield f"http://127.0.0.1:{server.server_port}"
    finally:
        server.shutdown()
        server.server_close()
        thread.join(timeout=2)


def free_port() -> int:
    with socket.socket() as listener:
        listener.bind(("127.0.0.1", 0))
        return int(listener.getsockname()[1])


def wait_until_listening(process: subprocess.Popen[str], port: int) -> None:
    deadline = time.monotonic() + 10
    while time.monotonic() < deadline:
        if process.poll() is not None:
            _, stderr = process.communicate(timeout=1)
            raise AssertionError(f"HTTP fixture exited early: {stderr}")
        with socket.socket() as client:
            client.settimeout(0.1)
            if client.connect_ex(("127.0.0.1", port)) == 0:
                return
        time.sleep(0.05)
    raise AssertionError("HTTP fixture did not start within 10 seconds")


@pytest.mark.asyncio
@pytest.mark.parametrize(
    ("path", "expected_access", "expected_protocol", "expected_exit"),
    [
        ("auth", AccessStatus.AUTH_REQUIRED, ProtocolStatus.UNKNOWN, 3),
        ("forbidden", AccessStatus.AUTH_REQUIRED, ProtocolStatus.UNKNOWN, 3),
        ("payment", AccessStatus.PAYMENT_REQUIRED, ProtocolStatus.UNKNOWN, 3),
        ("proxy-auth", AccessStatus.PROXY_AUTH_REQUIRED, ProtocolStatus.UNKNOWN, 3),
        ("rate-limited", AccessStatus.RATE_LIMITED, ProtocolStatus.UNKNOWN, 3),
        ("server-error", AccessStatus.SERVER_ERROR, ProtocolStatus.UNKNOWN, 4),
        ("missing", AccessStatus.OPEN, ProtocolStatus.NOT_MCP, 5),
        ("html", AccessStatus.OPEN, ProtocolStatus.NOT_MCP, 5),
    ],
)
async def test_real_http_failures_are_kept_distinct(
    path: str,
    expected_access: AccessStatus,
    expected_protocol: ProtocolStatus,
    expected_exit: int,
) -> None:
    with fault_server() as base_url:
        result = await probe_target(
            Target(
                name=path,
                transport=TransportKind.HTTP,
                address=f"{base_url}/{path}",
            ),
            timeout_seconds=2,
        )

    assert result.reachability is ReachabilityStatus.REACHABLE, result.error
    assert result.access is expected_access, result.error
    assert result.protocol is expected_protocol, result.error
    assert result.exit_code() == expected_exit


@pytest.mark.asyncio
async def test_real_http_fixture_negotiates_modern_protocol() -> None:
    port = free_port()
    fixture = Path(__file__).parent / "fixtures" / "healthy_http_server.py"
    process = subprocess.Popen(
        [sys.executable, str(fixture), str(port)],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.PIPE,
        text=True,
    )
    try:
        wait_until_listening(process, port)
        result = await probe_target(
            Target(
                name="healthy-http",
                transport=TransportKind.HTTP,
                address=f"http://127.0.0.1:{port}/mcp",
            ),
            timeout_seconds=10,
        )
    finally:
        process.terminate()
        try:
            process.wait(timeout=3)
        except subprocess.TimeoutExpired:
            process.kill()
            process.wait(timeout=3)

    assert result.reachability is ReachabilityStatus.REACHABLE, result.error
    assert result.protocol is ProtocolStatus.MODERN_2026
    assert result.access is AccessStatus.OPEN
    assert result.contract is ContractStatus.VALID
    assert [tool.name for tool in result.catalog.tools] == ["echo"]


@pytest.mark.asyncio
async def test_json_response_without_jsonrpc_is_invalid_protocol() -> None:
    with fault_server() as base_url:
        result = await probe_target(
            Target(
                name="bad-jsonrpc",
                transport=TransportKind.HTTP,
                address=f"{base_url}/bad-jsonrpc",
            ),
            timeout_seconds=2,
        )

    assert result.reachability is ReachabilityStatus.REACHABLE, result.error
    assert result.access is AccessStatus.OPEN
    assert result.protocol is ProtocolStatus.INVALID_JSONRPC, result.error


@pytest.mark.asyncio
async def test_timeout_after_valid_http_headers_remains_timeout() -> None:
    with fault_server() as base_url:
        result = await probe_target(
            Target(
                name="hang-after-headers",
                transport=TransportKind.HTTP,
                address=f"{base_url}/hang-after-headers",
            ),
            timeout_seconds=0.2,
        )

    assert result.reachability is ReachabilityStatus.TIMEOUT, result.error
    assert result.protocol is ProtocolStatus.UNKNOWN
