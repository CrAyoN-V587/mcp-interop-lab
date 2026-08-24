from __future__ import annotations

import json
import sqlite3
import sys
import threading
from collections.abc import Iterator
from contextlib import contextmanager
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from xml.etree import ElementTree

from typer.testing import CliRunner

from mcp_interop_lab.cli import app

FIXTURES = Path(__file__).parent / "fixtures"


class MixedStatusHandler(BaseHTTPRequestHandler):
    def do_POST(self) -> None:  # noqa: N802 - required by BaseHTTPRequestHandler
        status = 401 if self.path == "/auth" else 404
        self.send_response(status)
        self.send_header("Content-Length", "0")
        self.end_headers()

    def log_message(self, format: str, *args: object) -> None:
        return


@contextmanager
def mixed_status_server() -> Iterator[str]:
    server = ThreadingHTTPServer(("127.0.0.1", 0), MixedStatusHandler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        yield f"http://127.0.0.1:{server.server_port}"
    finally:
        server.shutdown()
        server.server_close()
        thread.join(timeout=2)


def _write_config(path: Path, trace: Path) -> None:
    executable = Path(sys.executable).as_posix()
    modern = (FIXTURES / "healthy_stdio_server.py").as_posix()
    legacy = (FIXTURES / "legacy_stdio_server.py").as_posix()
    trace_path = trace.as_posix()
    path.write_text(
        f"""version = 1

[[targets]]
name = "modern"
transport = "stdio"
address = '{executable}'
args = ['{modern}']
cwd = '.'
timeout_seconds = 10

[[targets]]
name = "legacy"
transport = "stdio"
address = '{executable}'
args = ['{legacy}', '{trace_path}']
cwd = '.'
timeout_seconds = 10
""",
        encoding="utf-8",
    )


def test_run_two_targets_writes_json_junit_and_database(tmp_path):
    config = tmp_path / "targets.toml"
    trace = tmp_path / "legacy-trace.txt"
    database = tmp_path / "artifacts" / "history.sqlite3"
    json_output = tmp_path / "artifacts" / "run.json"
    junit_output = tmp_path / "run.xml"
    _write_config(config, trace)

    json_result = CliRunner().invoke(
        app,
        [
            "run",
            "--config",
            str(config),
            "--database",
            str(database),
            "--format",
            "json",
            "--output",
            str(json_output),
        ],
    )

    assert json_result.exit_code == 0, json_result.output
    payload = json.loads(json_output.read_text(encoding="utf-8"))
    assert set(payload) >= {"summary", "results"}
    assert payload["summary"] == {
        "total": 2,
        "healthy": 2,
        "gated": 0,
        "failed": 0,
        "exit_code": 0,
    }
    assert [item["protocol"] for item in payload["results"]] == [
        "modern_2026",
        "legacy_2025",
    ]
    assert all(
        observation["category"] != "tools_called"
        for result in payload["results"]
        for observation in result["observations"]
    )
    with sqlite3.connect(database) as connection:
        assert connection.execute("SELECT COUNT(*) FROM probe_runs").fetchone()[0] == 2
    assert (database.parent / ".mcp-interop-lab-artifacts").is_file()
    assert trace.read_text(encoding="utf-8").splitlines() == [
        "server/discover",
        "initialize",
        "notifications/initialized",
        "tools/list",
        "resources/list",
        "prompts/list",
    ]

    junit_result = CliRunner().invoke(
        app,
        [
            "run",
            "--config",
            str(config),
            "--format",
            "junit",
            "--output",
            str(junit_output),
        ],
    )

    assert junit_result.exit_code == 0, junit_result.output
    root = ElementTree.parse(junit_output).getroot()
    assert root.tag == "testsuite"
    assert root.attrib["tests"] == "2"
    assert [case.attrib["name"] for case in root.findall("testcase")] == [
        "modern",
        "legacy",
    ]


def test_run_mixed_targets_continues_and_preserves_exit_severity(tmp_path) -> None:
    config = tmp_path / "mixed.toml"
    database = tmp_path / "artifacts" / "mixed.sqlite3"
    json_output = tmp_path / "artifacts" / "mixed.json"
    junit_output = tmp_path / "artifacts" / "mixed.xml"
    executable = Path(sys.executable).as_posix()
    modern = (FIXTURES / "healthy_stdio_server.py").as_posix()
    with mixed_status_server() as base_url:
        config.write_text(
            f"""version = 1

[[targets]]
name = "healthy"
transport = "stdio"
address = '{executable}'
args = ['{modern}']
timeout_seconds = 10

[[targets]]
name = "gated"
transport = "http"
address = "{base_url}/auth"
timeout_seconds = 2

[[targets]]
name = "not-mcp"
transport = "http"
address = "{base_url}/missing"
timeout_seconds = 2

[[targets]]
name = "missing-process"
transport = "stdio"
address = "mcp-lab-command-that-does-not-exist-6a80b9"
timeout_seconds = 2
""",
            encoding="utf-8",
        )
        json_result = CliRunner().invoke(
            app,
            [
                "run",
                "--config",
                str(config),
                "--database",
                str(database),
                "--format",
                "json",
                "--output",
                str(json_output),
            ],
        )
        junit_result = CliRunner().invoke(
            app,
            [
                "run",
                "--config",
                str(config),
                "--format",
                "junit",
                "--output",
                str(junit_output),
            ],
        )

    assert json_result.exit_code == 5, json_result.output
    payload = json.loads(json_output.read_text(encoding="utf-8"))
    assert payload["summary"] == {
        "total": 4,
        "healthy": 1,
        "gated": 1,
        "failed": 2,
        "exit_code": 5,
    }
    assert [item["target"]["name"] for item in payload["results"]] == [
        "healthy",
        "gated",
        "not-mcp",
        "missing-process",
    ]
    with sqlite3.connect(database) as connection:
        assert connection.execute("SELECT COUNT(*) FROM probe_runs").fetchone()[0] == 4

    assert junit_result.exit_code == 5, junit_result.output
    root = ElementTree.parse(junit_output).getroot()
    assert root.attrib["name"] == "mcp-interop-lab"
    assert root.attrib["tests"] == "4"
    assert root.attrib["failures"] == "2"
    assert root.attrib["skipped"] == "1"
    assert len(root.findall("testcase/failure")) == 2
    assert len(root.findall("testcase/skipped")) == 1
