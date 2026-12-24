# =====================================================================
#  STEP 3: one agent, two servers
#
#  TERMINAL 1:  python weather_server.py      (leave it running)
#  TERMINAL 2:  python step3_two_servers.py
# =====================================================================

import asyncio
from pathlib import Path

from dotenv import load_dotenv
from langchain.agents import create_agent
from langchain.mcp import MCPAdapter

load_dotenv()
math_file = Path(__file__).parent / "math_server.py"    # a file on this computer
weather_url = "http://127.0.0.1:8000/mcp"               # a web address


async def main():
    async with MCPAdapter(math_file) as math, MCPAdapter(weather_url) as weather:
        # join the tools from both servers into one list
        tools = await math.list_tools() + await weather.list_tools()

        agent = create_agent(model="openai:gpt-6-luna", tools=tools)

        questions = ["What is 12 multiplied by 8?", "What is the weather in Surat?"]
        for question in questions:
            result = await agent.ainvoke({"messages": question})
            print("Q:", question)
            print("A:", result["messages"][-1].text)
            print()


asyncio.run(main())
