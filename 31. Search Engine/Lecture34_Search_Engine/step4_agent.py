# =====================================================================
#  STEP 4: the agent. It reads your question and picks a tool.
#
#  RUN:    python step4_agent.py
#  NEEDS:  TAVILY_API_KEY and OPENAI_API_KEY in .env
#
#  Don't want the college tool? Delete the two lines marked (college).
# =====================================================================

from dotenv import load_dotenv
from langchain.agents import create_agent
from langchain.agents.middleware import (
    ModelCallLimitMiddleware,
    ToolCallLimitMiddleware,
)

# The tools we made in steps 1, 2 and 3
from step1_wikipedia_tool import search_wikipedia
from step2_two_more_tools import search_arxiv, search_web
from step3_college_tool import search_college  # (college)

load_dotenv()

# ---------- PART 1: The tools the agent may use ----------
tools = [
    search_wikipedia,
    search_arxiv,
    search_web,
    search_college,  # (college)
]

# ---------- PART 2: How the agent should behave ----------
system_prompt = """
You are a search assistant.
Pick the one tool that fits the question best. Never repeat the same search.
Answer in simple words, only from what the tools found.
If the tools found nothing useful, say so.
"""

# ---------- PART 3: Limits, so the agent can't run forever ----------
# For one question: at most 4 searches, and at most 8 calls to the AI
limits = [
    ToolCallLimitMiddleware(run_limit=4),
    ModelCallLimitMiddleware(run_limit=8),
]

# ---------- PART 4: The agent = model + tools + prompt + limits ----------
agent = create_agent(
    model="openai:gpt-6-luna",
    tools=tools,
    system_prompt=system_prompt,
    middleware=limits,
)

# ---------- PART 5: Try it ----------
if __name__ == "__main__":
    questions = [
        "Who built the Taj Mahal?",
        "What is the paper 1706.03762 about?",
        "What is the latest news about ISRO?",
        "What is the late fine in our college library?",
    ]

    for question in questions:
        print(f"Question: {question}")

        result = agent.invoke({"messages": question})

        # result["messages"] has every step. Find the tools the AI picked
        for message in result["messages"]:
            if message.type == "ai":
                for call in message.tool_calls:
                    tool_name = call["name"]
                    tool_input = call["args"]
                    print(f"Tool used: {tool_name} {tool_input}")

        # The last message is the final answer
        last_message = result["messages"][-1]
        print(f"Answer: {last_message.text}")
        print("-" * 60)
