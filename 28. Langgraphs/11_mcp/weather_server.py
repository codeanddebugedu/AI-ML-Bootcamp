# =====================================================================
#  weather_server.py: an MCP server that runs like a small website
#
#  START THIS FILE YOURSELF, in its own terminal, and leave it running:
#      python weather_server.py
#  Its address is:  http://127.0.0.1:8000/mcp
#  Stop it with Ctrl + C.
# =====================================================================

from fastmcp import FastMCP

mcp = FastMCP("Weather")


@mcp.tool
def get_weather(city: str) -> str:
    """Get the weather for a city."""
    return f"It is sunny in {city}."      # a pretend answer, for learning


if __name__ == "__main__":
    mcp.run(transport="http", host="127.0.0.1", port=8000, show_banner=False)
