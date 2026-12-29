# =====================================================================
#  EXTRA 2: a real chat screen that remembers
#
#  RUN:  streamlit run extra2_chat_memory.py
#  TRY:  "My name is Riya."   and then   "What is my name?"
#
#  THE IDEA: the AI remembers nothing by itself. So we save every message
#  in a list, and send the whole list to the AI each time.
# =====================================================================

import streamlit as st
from langchain_core.output_parsers import StrOutputParser
from langchain_openai import ChatOpenAI

# ---------- PART 1: The page ----------
api_key = st.sidebar.text_input("Your OpenAI API key:", type="password")
st.title("Doubt Solver Chat")

# ---------- PART 2: The memory (a list of messages) ----------
# Streamlit runs this whole file again after every message, so a normal
# list would become empty each time. st.session_state keeps its data.

# The first time, there is no list yet, so make an empty one
if "messages" not in st.session_state:
    st.session_state.messages = []

# A shorter name for the same list
messages = st.session_state.messages

# Each message in the list is a dictionary with 2 things:
#   role    = who wrote it ("user" is you, "assistant" is the AI)
#   content = the text

# ---------- PART 3: Show all the old messages ----------
for message in messages:
    # st.chat_message makes a chat bubble
    with st.chat_message(message["role"]):
        st.write(message["content"])

# ---------- PART 4: The box to type a new message ----------
question = st.chat_input("Type your question")

# ---------- PART 5: When the user sends a message, ask the AI ----------
if question:

    if api_key == "":
        st.warning("Please enter your OpenAI API key in the sidebar.")

    else:
        # 1) Save the user's message in the list, and show it
        messages.append({"role": "user", "content": question})
        with st.chat_message("user"):
            st.write(question)

        # 2) Make the chain. There is no prompt template this time,
        #    because we send our own list of messages
        model = ChatOpenAI(
            model="gpt-6-luna",
            api_key=api_key,
            reasoning_effort="none",
        )
        parser = StrOutputParser()
        chain = model | parser

        # 3) Put the system message first, then the whole chat after it
        system_message = {
            "role": "system",
            "content": "You are a friendly teacher. Answer in simple words.",
        }
        full_chat = [system_message] + messages

        # 4) Show the answer word by word (same as extra 1).
        #    st.write_stream also gives us the full answer at the end
        with st.chat_message("assistant"):
            answer = st.write_stream(chain.stream(full_chat))

        # 5) Save the AI's answer in the list too
        messages.append({"role": "assistant", "content": answer})
