"""A deterministic legacy-only MCP stdio peer.

This fixture intentionally rejects ``server/discover`` and implements only
the 2025-11-25 initialize-era messages needed by the read-only probe. It uses
the standard library so a future SDK server change cannot silently make the
fixture modern-capable.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any

TRACE = Path(sys.argv[1]) if len(sys.argv) > 1 else None


def write_trace(method: str) -> None:
    if TRACE is not None:
        with TRACE.open("a", encoding="utf-8") as stream:
            stream.write(method + "\n")


def respond(request_id: Any, *, result: Any = None, error: Any = None) -> None:
    message: dict[str, Any] = {"jsonrpc": "2.0", "id": request_id}
    if error is not None:
        message["error"] = error
    else:
        message["result"] = result
    sys.stdout.write(json.dumps(message, separators=(",", ":")) + "\n")
    sys.stdout.flush()


def handle(message: dict[str, Any]) -> None:
    method = str(message.get("method", ""))
    write_trace(method)
    request_id = message.get("id")
    if request_id is None:
        return
    if method == "server/discover":
        respond(
            request_id,
            error={"code": -32601, "message": "Method not found: server/discover"},
        )
    elif method == "initialize":
        respond(
            request_id,
            result={
                "protocolVersion": "2025-11-25",
                "capabilities": {"tools": {}, "resources": {}, "prompts": {}},
                "serverInfo": {"name": "legacy-stdio-fixture", "version": "0.1.0"},
            },
        )
    elif method == "tools/list":
        respond(
            request_id,
            result={
                "tools": [
                    {
                        "name": "legacy_echo",
                        "description": "A tool that the probe must only list.",
                        "inputSchema": {
                            "type": "object",
                            "properties": {"message": {"type": "string"}},
                            "required": ["message"],
                        },
                    }
                ]
            },
        )
    elif method == "resources/list":
        respond(
            request_id,
            result={
                "resources": [
                    {
                        "uri": "legacy://status",
                        "name": "legacy_status",
                        "description": "Legacy fixture status.",
                    }
                ]
            },
        )
    elif method == "prompts/list":
        respond(
            request_id,
            result={
                "prompts": [
                    {
                        "name": "legacy_greeting",
                        "description": "A deterministic legacy prompt.",
                        "arguments": [],
                    }
                ]
            },
        )
    else:
        respond(
            request_id,
            error={"code": -32601, "message": f"Method not found: {method}"},
        )


for line in sys.stdin:
    try:
        handle(json.loads(line))
    except (json.JSONDecodeError, TypeError) as error:
        respond(None, error={"code": -32700, "message": str(error)})
