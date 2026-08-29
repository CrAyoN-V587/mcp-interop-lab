# MCP Interop Lab

[English](https://github.com/CrAyoN-V587/mcp-interop-lab/blob/main/README.md) | [简体中文](https://github.com/CrAyoN-V587/mcp-interop-lab/blob/main/README.zh-CN.md)

[![CI](https://github.com/CrAyoN-V587/mcp-interop-lab/actions/workflows/ci.yml/badge.svg)](https://github.com/CrAyoN-V587/mcp-interop-lab/actions/workflows/ci.yml)

Read-only diagnostics for the MCP integration boundary. `mcp-interop-lab` probes a server directly, records the protocol and catalog it actually exposes, and turns an ambiguous “MCP does not work” report into a small, repeatable result.

![Terminal demo](https://raw.githubusercontent.com/CrAyoN-V587/mcp-interop-lab/main/docs/assets/terminal-demo.svg)

The `0.2.0` repository milestone is intentionally small and local-first: it uses deterministic stdio fixtures, supports Streamable HTTP, and never calls business tools. It is useful when a server author needs to separate reachability, protocol negotiation, access, contract, and catalog drift before investigating a real host such as Codex or VS Code.

## 30-second quickstart

The demo is self-contained. It runs the repository’s real modern-2026 and legacy-2025 stdio fixtures, repeats the batch, and checks the catalog for semantic drift; no external MCP server is required.

```powershell
python -m venv .venv
.\.venv\Scripts\python -m pip install -e ".[dev]"
.\scripts\demo.ps1
```

The expected result is two healthy targets, one modern and one legacy protocol, followed by an empty catalog diff and exit code `0`. This is an abridged outcome; the script prints the full Rich tables and JSON diff:

```text
Modern 2026 + legacy 2025 batch
example-modern   reachable   modern_2026   tools=1 resources=1 prompts=1
example-legacy   reachable   legacy_2025   tools=1 resources=1 prompts=1
MCP catalog semantic diff   none   No semantic catalog changes
total       2    healthy 2    gated 0    failed 0    exit code 0
```

On Linux or WSL, use the same virtual environment with `python -m pip install -e ".[dev]"` and run the equivalent commands from [`mcp-lab.example.toml`](https://github.com/CrAyoN-V587/mcp-interop-lab/blob/main/mcp-lab.example.toml). The project’s CI keeps Windows and Ubuntu paths covered.

## Install from the repository and probe a server

`0.2.0` is distributed from this repository rather than PyPI. Runtime dependencies are the official MCP Python SDK and Typer; development extras add pytest, pytest-asyncio, and Ruff.

```powershell
# HTTP / Streamable HTTP
.\.venv\Scripts\mcp-lab check http://127.0.0.1:8000/mcp

# stdio
.\.venv\Scripts\mcp-lab check .\.venv\Scripts\python.exe `
  --transport stdio `
  --arg tests\fixtures\healthy_stdio_server.py

# Save JSON or JUnit evidence
.\.venv\Scripts\mcp-lab check http://127.0.0.1:8000/mcp `
  --format json `
  --output artifacts\probe.json
```

For several known targets, use the versioned TOML file and preserve each run in SQLite:

```powershell
.\.venv\Scripts\mcp-lab run `
  --config mcp-lab.example.toml `
  --database artifacts\history.sqlite3 `
  --format junit `
  --output artifacts\batch.xml

.\.venv\Scripts\mcp-lab diff example-modern `
  --database artifacts\history.sqlite3
```

`@python` in the example config resolves to the interpreter running `mcp-lab`, so the fixture and the probe use the same environment. Run `mcp-lab clean` when the generated, marked `artifacts` directory is no longer needed.

## What is implemented

The `0.2.0` repository milestone includes:

- read-only stdio and Streamable HTTP probing;
- modern `server/discover` with a legacy `initialize` fallback;
- separate reachability, protocol, access, contract, integration, and confidence states;
- deterministic fixtures for healthy, legacy, timeout, authentication, proxy, rate-limit, invalid-response, and process-error paths;
- tools/resources/prompts catalog snapshots with semantic add/remove/schema diff;
- strict multi-target TOML runs with terminal, JSON, JUnit, SQLite history, and explicit exit codes;
- Windows/Ubuntu CI, packaging metadata checks, and a clean wheel install/version check.

The probe does not call business tools. Failed runs remain visible in history but do not become a false “all tools were deleted” diff.

## What is planned — and deliberately paused

The next milestone is the **Host Differential Doctor**, but implementation is paused until a real, redacted case exists where the same target succeeds under direct probing and fails in a real MCP host.

The first 0.3 slice will be limited to one host, one evidence format, and one observed mismatch state. It will compare host observations with a nearby direct probe and produce a replayable summary. It will not add a dashboard, OAuth debugger, security score, registry scanner, generic client simulator, or host plugin framework without evidence that one is needed.

If you have such a case, capture both sides before restarting or changing configuration and open a [host mismatch report](https://github.com/CrAyoN-V587/mcp-interop-lab/issues/new?template=host-mismatch.yml). Keep raw screenshots, logs, and configuration in your private `.local-cases/` directory; publish only the smallest redacted summary. See the [evidence guide](https://github.com/CrAyoN-V587/mcp-interop-lab/blob/main/docs/host-evidence-guide.md).

## Why this project

[MCP Inspector](https://github.com/modelcontextprotocol/inspector) is the right general-purpose inspector, and [MCP Conformance](https://github.com/modelcontextprotocol/conformance) is the right protocol compliance reference. This project occupies a narrower learning and troubleshooting space: fixture-driven, repeatable direct observations and the evidence boundary between a server and a real host. It does not attempt to replace either project.

## Development

```powershell
.\.venv\Scripts\python -m pytest -q -p no:cacheprovider
.\.venv\Scripts\python -m ruff check --no-cache .
```

Read the [development environment guide](https://github.com/CrAyoN-V587/mcp-interop-lab/blob/main/docs/local-environment.md) for optional tools, the [architecture](https://github.com/CrAyoN-V587/mcp-interop-lab/blob/main/docs/architecture.md) for the state model, and [PROJECT.md](https://github.com/CrAyoN-V587/mcp-interop-lab/blob/main/PROJECT.md) for the current recovery point. Contributions should include a focused test or fixture when behavior changes. Do not submit credentials, private host configuration, or full local paths.

中文说明见 [README.zh-CN.md](https://github.com/CrAyoN-V587/mcp-interop-lab/blob/main/README.zh-CN.md)。

## License

[MIT](https://github.com/CrAyoN-V587/mcp-interop-lab/blob/main/LICENSE)
