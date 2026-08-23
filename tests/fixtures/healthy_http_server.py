from __future__ import annotations

import sys

from mcp.server import MCPServer

mcp = MCPServer("healthy-http-fixture", version="0.1.0")


@mcp.tool()
def echo(message: str) -> str:
    """Return a message. The interop probe lists this tool but never calls it."""
    return message


if __name__ == "__main__":
    mcp.run(
        transport="streamable-http",
        host="127.0.0.1",
        port=int(sys.argv[1]),
    )
