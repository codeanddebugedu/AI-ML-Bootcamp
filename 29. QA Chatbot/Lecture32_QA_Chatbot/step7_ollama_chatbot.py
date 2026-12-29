# =====================================================================
#  STEP 7: the full chatbot with Ollama (free, runs on your computer)
#
#  FIRST:  ollama pull gemma3:1b
#          ollama pull llama3.2:1b
#  RUN:    streamlit run step7_ollama_chatbot.py
#
#  This is the same as step 4, but with the Ollama model from step 6.
#  Look for the word CHANGED.
# =====================================================================

import streamlit as st
from dotenv import load_dotenv
from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate
from langchain_ollama import ChatOllama   # CHANGED: Ollama, not OpenAI

# Read the LangSmith settings from the .env file
load_dotenv()

# ---------- PART 1: The sidebar ----------
# CHANGED: no API key box, and the model names are different
st.sidebar.title("Settings")
model_name = st.sidebar.selectbox("Model:", ["gemma3:1b", "llama3.2:1b"])
temperature = st.sidebar.slider("Temperature:", 0.0, 1.0, 0.7)
max_tokens = st.sidebar.slider("Max tokens:", 50, 1000, 300)

# ---------- PART 2: The main page ----------
st.title("Doubt Solver (Ollama)")
question = st.text_input("Your question:")

# ---------- PART 3: The prompt and the parser ----------
prompt = ChatPromptTemplate.from_messages([
    ("system", "You are a friendly teacher. Answer in simple words."),
    ("user", "{question}"),
])
parser = StrOutputParser()

# ---------- PART 4: When the button is clicked, ask the AI ----------
if st.button("Ask"):

    # CHANGED: we check only the question, because there is no API key
    if question == "":
        st.warning("Please type a question.")

    else:
        # CHANGED: the Ollama model from step 6
        model = ChatOllama(
            model=model_name,
            temperature=temperature,
            num_predict=max_tokens,
        )

        chain = prompt | model | parser

        # Show "Thinking..." on the page while we wait for the answer
        with st.spinner("Thinking..."):
            answer = chain.invoke({"question": question})

        st.write(answer)
