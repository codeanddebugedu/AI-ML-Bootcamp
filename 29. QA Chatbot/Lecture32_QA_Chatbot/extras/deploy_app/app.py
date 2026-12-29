# =====================================================================
#  The app we put online = extra 2 + a clear message for a wrong key
#
#  TEST IT FIRST ON YOUR COMPUTER:   streamlit run app.py
#
#  Every visitor types their own OpenAI key, so you don't pay for them
#  and there is no secret inside this file.
#
#  Look for the word CHANGED to see what is different from extra 2.
# =====================================================================

import streamlit as st
from langchain_core.output_parsers import StrOutputParser
from langchain_openai import ChatOpenAI
from openai import AuthenticationError   # CHANGED: the "wrong key" error

# ---------- PART 1: The page ----------
api_key = st.sidebar.text_input("Your OpenAI API key:", type="password")
st.title("Doubt Solver Chat")

# ---------- PART 2: The memory (a list of messages) ----------
# st.session_state keeps its data when Streamlit runs this file again

# The first time, there is no list yet, so make an empty one
if "messages" not in st.session_state:
    st.session_state.messages = []

# A shorter name for the same list
messages = st.session_state.messages

# ---------- PART 3: Show all the old messages ----------
for message in messages:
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

        # 2) Make the chain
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

        # CHANGED: try = run this code, but be ready for an error
        try:
            # 4) Show the answer word by word
            with st.chat_message("assistant"):
                answer = st.write_stream(chain.stream(full_chat))

            # 5) Save the AI's answer in the list too
            messages.append({"role": "assistant", "content": answer})

        # CHANGED: this runs only if the key is wrong
        except AuthenticationError:
            st.error("This API key is not correct. Please check it.")

            # Remove the last message, because it got no answer
            messages.pop()
