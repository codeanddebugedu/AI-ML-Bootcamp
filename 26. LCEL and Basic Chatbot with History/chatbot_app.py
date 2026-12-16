# =====================================================================
#  chatbot_app.py: a chat web page that REMEMBERS the conversation
#
#  Everything from notebook 1 in one small app:
#    * create_agent + InMemorySaver   -> memory per conversation (thread)
#    * @dynamic_prompt + context      -> the user picks the reply language
#    * @before_model trimming         -> history never grows too big
#    * stream_mode="messages"         -> replies appear word by word
#
#  RUN (inside this folder):   xi
#  Needs GROQ_API_KEY in your .env file.
# =====================================================================

import uuid
from dataclasses import dataclass
from typing import Any

import streamlit as st
from dotenv import load_dotenv
from langchain.agents import AgentState, create_agent
from langchain.agents.middleware import ModelRequest, before_model, dynamic_prompt
from langchain.messages import RemoveMessage
from langchain_core.messages import trim_messages
from langchain_core.messages.utils import count_tokens_approximately
from langchain_groq import ChatGroq
from langchain_ollama import ChatOllama
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.graph.message import REMOVE_ALL_MESSAGES
from langgraph.runtime import Runtime

load_dotenv()  # reads GROQ_API_KEY (and optional LANGSMITH_ settings)

LANGUAGES = ["English", "Hindi", "Gujarati", "Tamil", "Marathi", "Bengali"]


# ---------- 1) Context: extra info sent with every message ----------
@dataclass
class ChatContext:
    language: str = "English"


# ---------- 2) System prompt built fresh before every model call ----------
@dynamic_prompt
def language_prompt(request: ModelRequest) -> str:
    language = request.runtime.context.language
    return (
        f"You are a friendly, helpful assistant. "
        f"Keep answers short and simple. Always reply in {language}."
    )


# ---------- 3) Keep only the newest part of the history ----------
@before_model
def trim_history(state: AgentState, runtime: Runtime) -> dict[str, Any] | None:
    messages = state["messages"]
    trimmed = trim_messages(
        messages,
        max_tokens=2000,  # about 8,000 characters of history
        strategy="last",
        token_counter=count_tokens_approximately,
        start_on="human",
    )
    if len(trimmed) == len(messages):
        return None  # short enough: change nothing
    return {"messages": [RemoveMessage(id=REMOVE_ALL_MESSAGES), *trimmed]}


# ---------- 4) Build the chatbot ONCE ----------
# Streamlit re-runs this whole file after every message. @st.cache_resource
# keeps the same chatbot (and its memory) instead of making a new one each time.
@st.cache_resource
def get_chatbot():
    # model = ChatGroq(model="openai/gpt-oss-20b", reasoning_effort="low")
    model = ChatOllama(model="gemma3:1b")  # local model served by Ollama
    return create_agent(
        model=model,
        tools=[],
        middleware=[language_prompt, trim_history],
        context_schema=ChatContext,
        checkpointer=InMemorySaver(),
    )


chatbot = get_chatbot()


# ---------- 5) One thread_id per browser tab ----------
# st.session_state keeps values between re-runs for THIS user only.
if "thread_id" not in st.session_state:
    st.session_state.thread_id = str(uuid.uuid4())  # a random, unique id

config = {"configurable": {"thread_id": st.session_state.thread_id}}


# ---------- 6) Sidebar ----------
with st.sidebar:
    st.header("Settings")
    language = st.selectbox("Reply language", LANGUAGES)
    if st.button("New chat"):
        st.session_state.thread_id = str(uuid.uuid4())  # fresh, empty thread
        st.rerun()
    st.caption(f"Thread: {st.session_state.thread_id[:8]}")


# ---------- 7) Show the conversation saved in memory ----------
st.title("Chatbot With Memory")
st.caption("LangChain create_agent + InMemorySaver + Groq (openai/gpt-oss-20b)")

saved = chatbot.get_state(config).values.get("messages", [])
for message in saved:
    if message.type in ("human", "ai") and message.content:
        with st.chat_message("user" if message.type == "human" else "assistant"):
            st.markdown(message.content)


# ---------- 8) Send a new message and stream the reply ----------
def stream_reply(text):
    """Yield the reply piece by piece, for st.write_stream."""
    for piece, info in chatbot.stream(
        {"messages": [{"role": "user", "content": text}]},
        config,
        context=ChatContext(language=language),
        stream_mode="messages",
    ):
        if info.get("langgraph_node") == "model" and piece.content:
            yield piece.content


if user_text := st.chat_input("Type your message..."):
    with st.chat_message("user"):
        st.markdown(user_text)
    with st.chat_message("assistant"):
        st.write_stream(stream_reply(user_text))
