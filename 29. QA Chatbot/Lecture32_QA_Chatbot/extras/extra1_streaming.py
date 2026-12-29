# =====================================================================
#  EXTRA 1: show the answer word by word
#
#  RUN:  streamlit run extra1_streaming.py
#
#  This is a short version of step 4 (no model list and no sliders).
#  Look for the word CHANGED to see what is new.
# =====================================================================

import streamlit as st
from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate
from langchain_openai import ChatOpenAI

# ---------- PART 1: The page ----------
api_key = st.sidebar.text_input("Your OpenAI API key:", type="password")

st.title("Doubt Solver")
question = st.text_input("Your question:")

# ---------- PART 2: The prompt and the parser (same as step 4) ----------
prompt = ChatPromptTemplate.from_messages([
    ("system", "You are a friendly teacher. Answer in simple words."),
    ("user", "{question}"),
])
parser = StrOutputParser()

# ---------- PART 3: When the button is clicked, ask the AI ----------
if st.button("Ask"):

    if api_key == "":
        st.warning("Please enter your OpenAI API key in the sidebar.")

    elif question == "":
        st.warning("Please type a question.")

    else:
        model = ChatOpenAI(
            model="gpt-6-luna",
            api_key=api_key,
            reasoning_effort="none",
        )

        chain = prompt | model | parser

        # CHANGED: stream, not invoke
        # invoke = wait for the full answer
        # stream = get the answer in small pieces, as the AI writes it
        pieces = chain.stream({"question": question})

        # CHANGED: st.write_stream, not st.write
        # It shows each piece on the page as soon as it arrives
        st.write_stream(pieces)
