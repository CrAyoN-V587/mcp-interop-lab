from __future__ import annotations

import sys
from pathlib import Path
from xml.etree import ElementTree

from typer.testing import CliRunner

from mcp_interop_lab.cli import app

FIXTURE = Path(__file__).parent / "fixtures" / "healthy_stdio_server.py"


def test_check_writes_junit_database_and_artifact_marker(tmp_path) -> None:
    artifacts = tmp_path / "artifacts"
    report = artifacts / "probe.xml"
    database = artifacts / "history.sqlite3"

    result = CliRunner().invoke(
        app,
        [
            "check",
            sys.executable,
            "--transport",
            "stdio",
            "--arg",
            str(FIXTURE),
            "--format",
            "junit",
            "--output",
            str(report),
            "--database",
            str(database),
        ],
    )

    assert result.exit_code == 0, result.output
    assert ElementTree.parse(report).getroot().tag == "testsuite"
    assert database.is_file()
    assert (artifacts / ".mcp-interop-lab-artifacts").is_file()


def test_clean_refuses_unmarked_directory(tmp_path) -> None:
    artifacts = tmp_path / "artifacts"
    artifacts.mkdir()
    important = artifacts / "unrelated.txt"
    important.write_text("keep", encoding="utf-8")

    result = CliRunner().invoke(
        app,
        ["clean", "--artifacts-dir", str(artifacts)],
    )

    assert result.exit_code == 2
    assert "refusing to remove unmarked directory" in result.output
    assert important.read_text(encoding="utf-8") == "keep"


def test_check_does_not_adopt_preexisting_unmarked_artifacts(tmp_path) -> None:
    artifacts = tmp_path / "artifacts"
    artifacts.mkdir()
    important = artifacts / "unrelated.txt"
    important.write_text("keep", encoding="utf-8")
    report = artifacts / "probe.json"

    check_result = CliRunner().invoke(
        app,
        [
            "check",
            sys.executable,
            "--transport",
            "stdio",
            "--arg",
            str(FIXTURE),
            "--format",
            "json",
            "--output",
            str(report),
        ],
    )

    assert check_result.exit_code == 0, check_result.output
    assert report.is_file()
    assert not (artifacts / ".mcp-interop-lab-artifacts").exists()
    clean_result = CliRunner().invoke(
        app,
        ["clean", "--artifacts-dir", str(artifacts)],
    )
    assert clean_result.exit_code == 2
    assert important.read_text(encoding="utf-8") == "keep"
    assert report.is_file()


def test_clean_removes_marked_directory(tmp_path) -> None:
    artifacts = tmp_path / "artifacts"
    artifacts.mkdir()
    (artifacts / ".mcp-interop-lab-artifacts").touch()
    (artifacts / "generated.json").write_text("{}", encoding="utf-8")

    result = CliRunner().invoke(
        app,
        ["clean", "--artifacts-dir", str(artifacts)],
    )

    assert result.exit_code == 0
    assert not artifacts.exists()
