# =====================================================================
#  STEP 2: give the math server's tools to an agent
#
#  RUN:  python step2_agent.py
# =====================================================================

import asyncio
from pathlib import Path

from dotenv import load_dotenv
from langchain.agents import create_agent
from langchain.mcp import MCPAdapter

load_dotenv()
math_file = Path(__file__).parent / "math_server.py"


async def main():
    async with MCPAdapter(math_file) as math:
        tools = await math.list_tools()

        # The same create_agent as before. The tools just come from a server.
        agent = create_agent(model="openai:gpt-6-luna", tools=tools)

        # ainvoke is the async version of invoke
        result = await agent.ainvoke(
            {"messages": "What is 5 multiplied by 10, then add 7?"}
        )
        print(result["messages"][-1].text)


asyncio.run(main())
