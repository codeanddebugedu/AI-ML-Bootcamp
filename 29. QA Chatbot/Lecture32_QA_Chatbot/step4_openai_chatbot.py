# =====================================================================
#  STEP 4: the full chatbot = step 2 (web page) + step 3 (AI)
#
#  RUN:  streamlit run step4_openai_chatbot.py
#
#  Nothing here is new, except st.warning and st.spinner.
# =====================================================================

import streamlit as st
from dotenv import load_dotenv
from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate
from langchain_openai import ChatOpenAI

# Read the LangSmith settings from the .env file (we use them in step 5)
load_dotenv()

# ---------- PART 1: The sidebar (same as step 2) ----------
st.sidebar.title("Settings")
api_key = st.sidebar.text_input("Your OpenAI API key:", type="password")
model_name = st.sidebar.selectbox("Model:", ["gpt-6-luna", "gpt-6.1-terra", "gpt-6-sol"])
temperature = st.sidebar.slider("Temperature:", 0.0, 1.0, 0.7)
max_tokens = st.sidebar.slider("Max tokens:", 50, 1000, 300)

# ---------- PART 2: The main page (same as step 1) ----------
st.title("Doubt Solver")
question = st.text_input("Your question:")

# ---------- PART 3: The prompt and the parser (same as step 3) ----------
prompt = ChatPromptTemplate.from_messages([
    ("system", "You are a friendly teacher. Answer in simple words."),
    ("user", "{question}"),
])
parser = StrOutputParser()

# ---------- PART 4: When the button is clicked, ask the AI ----------
if st.button("Ask"):

    # First, check that nothing is empty. st.warning shows a yellow message
    if api_key == "":
        st.warning("Please enter your OpenAI API key in the sidebar.")

    elif question == "":
        st.warning("Please type a question.")

    # Everything is filled in, so ask the AI
    else:
        # Same model as step 3, but the values now come from the sidebar
        model = ChatOpenAI(
            model=model_name,
            api_key=api_key,
            temperature=temperature,
            max_tokens=max_tokens,
            reasoning_effort="none",   # GPT-6 needs this when we use temperature
        )

        chain = prompt | model | parser

        # Show "Thinking..." on the page while we wait for the answer
        with st.spinner("Thinking..."):
            answer = chain.invoke({"question": question})

        st.write(answer)
