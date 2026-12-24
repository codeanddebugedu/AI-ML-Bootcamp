# =====================================================================
#  agent.py: the ReAct agent from notebook 05, in its own file
#
#  LangSmith Studio reads the variable called "graph" from this file.
#  To open Studio, run this in the 10_studio folder:   langgraph dev
# =====================================================================

from dotenv import load_dotenv
from langchain.chat_models import init_chat_model
from langgraph.graph import START, MessagesState, StateGraph
from langgraph.prebuilt import ToolNode, tools_condition

load_dotenv()   # reads the keys from your .env file


# ---------- 1) The tools ----------
def add(a: int, b: int) -> int:
    """Add two numbers."""
    return a + b


def multiply(a: int, b: int) -> int:
    """Multiply two numbers."""
    return a * b


tools = [add, multiply]

# ---------- 2) The model ----------
model = init_chat_model("openai:gpt-6-luna")
model_with_tools = model.bind_tools(tools)


# ---------- 3) The chatbot step ----------
def chatbot(state: MessagesState):
    reply = model_with_tools.invoke(state["messages"])
    return {"messages": [reply]}


# ---------- 4) The graph ----------
builder = StateGraph(MessagesState)
builder.add_node("chatbot", chatbot)
builder.add_node("tools", ToolNode(tools))

builder.add_edge(START, "chatbot")
builder.add_conditional_edges("chatbot", tools_condition)
builder.add_edge("tools", "chatbot")

graph = builder.compile()
