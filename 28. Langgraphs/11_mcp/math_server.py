# =====================================================================
#  math_server.py: an MCP server with two tools
#
#  You don't start this file yourself. The client starts it for you.
# =====================================================================

from fastmcp import FastMCP

mcp = FastMCP("Math")          # give the server a name


@mcp.tool                      # this makes the function a tool
def add(a: int, b: int) -> int:
    """Add two numbers."""
    return a + b


@mcp.tool
def multiply(a: int, b: int) -> int:
    """Multiply two numbers."""
    return a * b


if __name__ == "__main__":
    mcp.run(show_banner=False, log_level="ERROR")   # wait for a client
