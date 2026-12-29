# =====================================================================
#  The app we put online = step 5, but every visitor types their own keys
#
#  So you don't pay for them, and there is no secret inside this file.
#  The college tool is not here, because it needs a third key.
#  Look for the word CHANGED to see what is different from step 5.
#
#  TEST IT FIRST:   streamlit run app.py
# =====================================================================

import streamlit as st
from langchain.agents import create_agent
from langchain.agents.middleware import ModelCallLimitMiddleware, ToolCallLimitMiddleware
from langchain_groq import ChatGroq

from tools import make_search_web, search_arxiv, search_wikipedia

system_prompt = """
You are a search assistant.
Pick the one tool that fits the question best. Never repeat the same search.
Answer in simple words, only from what the tools found.
If the tools found nothing useful, say so.
"""


# ---------- PART 1: Make the agent with the visitor's keys (CHANGED) ----------
def make_agent(groq_key, tavily_key):
    model = ChatGroq(model="openai/gpt-oss-20b", api_key=groq_key)
    search_web = make_search_web(tavily_key)

    agent = create_agent(
        model=model,
        tools=[search_wikipedia, search_arxiv, search_web],
        system_prompt=system_prompt,
        middleware=[
            ToolCallLimitMiddleware(run_limit=4),
            ModelCallLimitMiddleware(run_limit=8),
        ],
    )
    return agent


# ---------- PART 2: Run the agent and show its steps ----------
def run_agent(agent, messages):   # CHANGED: we also give it the agent
    with st.status("Thinking...") as status:
        result = agent.invoke({"messages": messages})

        for message in result["messages"]:

            # The AI picked a tool
            if message.type == "ai":
                for call in message.tool_calls:
                    tool_name = call["name"]
                    tool_input = call["args"]
                    st.write(f"**{tool_name}**: {tool_input}")

            # The tool sent back its result
            if message.type == "tool":
                st.caption(f"{message.text[:200]}...")

        status.update(label="Done. Click to see the steps.", state="complete")

    last_message = result["messages"][-1]
    return last_message.text


# ---------- PART 3: The page and the chat memory ----------
st.title("Search Assistant")
st.write("I can search Wikipedia, research papers and the web.")

# CHANGED: boxes for the keys
st.sidebar.title("Your keys")
groq_key = st.sidebar.text_input("Groq key:", type="password")
tavily_key = st.sidebar.text_input("Tavily key:", type="password")
st.sidebar.write("Both are free: console.groq.com and tavily.com")

if "messages" not in st.session_state:
    st.session_state.messages = []

# A shorter name for the same list
messages = st.session_state.messages

# Show the old messages
for message in messages:
    with st.chat_message(message["role"]):
        st.write(message["content"])

# ---------- PART 4: A new question ----------
question = st.chat_input("Ask me anything")

if question:

    # CHANGED: check the keys first
    if groq_key == "" or tavily_key == "":
        st.warning("Please enter both keys in the sidebar.")

    else:
        # Save and show the question
        messages.append({"role": "user", "content": question})
        with st.chat_message("user"):
            st.write(question)

        # Get and show the answer
        with st.chat_message("assistant"):
            try:
                agent = make_agent(groq_key, tavily_key)   # CHANGED

                # Only the last 6 messages, to stay inside the free Groq limit
                answer = run_agent(agent, messages[-6:])
            except Exception as error:
                print(f"Error: {error}")   # the real error, in the terminal
                answer = "Something went wrong. Check your keys, wait a minute and ask again."

            st.write(answer)

        # Save the answer
        messages.append({"role": "assistant", "content": answer})
