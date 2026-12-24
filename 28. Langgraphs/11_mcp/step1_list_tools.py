# =====================================================================
#  STEP 1: connect to the math server and see its tools (no AI yet)
#
#  RUN:  python step1_list_tools.py
# =====================================================================

import asyncio
from pathlib import Path

from langchain.mcp import MCPAdapter

math_file = Path(__file__).parent / "math_server.py"   # the server is in this folder


async def main():
    # "async with" starts the server, and stops it when we are done
    async with MCPAdapter(math_file) as math:
        tools = await math.list_tools()

        for tool in tools:
            print(tool.name, "-", tool.description)


asyncio.run(main())   # MCP code is async, so we start it like this
