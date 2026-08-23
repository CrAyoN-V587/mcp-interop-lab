from mcp.server import MCPServer

mcp = MCPServer("healthy-stdio-fixture", version="0.1.0")


@mcp.tool()
def echo(message: str) -> str:
    """Return a message. The interop probe lists this tool but never calls it."""
    return message


@mcp.resource("fixture://status")
def status() -> str:
    """Return fixture status."""
    return "healthy"


@mcp.prompt()
def greeting(name: str) -> str:
    """Build a deterministic greeting."""
    return f"Hello, {name}!"


if __name__ == "__main__":
    mcp.run(transport="stdio")
