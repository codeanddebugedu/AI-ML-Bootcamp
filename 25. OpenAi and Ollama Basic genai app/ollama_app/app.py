# =====================================================================
#  Lecture 26: a simple question-answer web app
#  Streamlit (the web page) + LangChain (the chain) + Ollama (the free,
#  local LLM). Model used: gemma3:1b
#
#  BEFORE YOU RUN THIS FILE
#    1. Install Ollama from https://ollama.com and open it once.
#    2. In a terminal, download the model (about 815 MB, only once):
#           ollama pull gemma3:1b
#    3. Install the packages:  pip install -r requirements.txt
#
#  HOW TO RUN
#    Open a terminal INSIDE this folder (ollama_app) and type:
#           streamlit run app.py
#    A browser tab opens at http://localhost:8501
#    (If you see "File does not exist: app.py", you are in the wrong
#     folder. Use  cd ollama_app  first.)
# =====================================================================

from dotenv import load_dotenv  # reads the .env file
import streamlit as st  # builds the web page
from langchain_ollama import ChatOllama  # talks to Ollama
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser

# 1) Load the LangSmith settings from .env (LANGSMITH_TRACING,
#    LANGSMITH_API_KEY, LANGSMITH_AGENT_ID, LANGSMITH_AGENT_ENVIRONMENT).
#    Every question you ask will then show up as a trace in LangSmith.
#    No OpenAI key is needed for this app: the model runs on your computer.
load_dotenv()

# 2) The prompt: a fixed "system" instruction + the user's question.
#    {question} is a blank that we fill in later.
prompt = ChatPromptTemplate.from_messages(
    [
        (
            "system",
            "You are a helpful assistant. Answer the user's question "
            "clearly and simply, in a long paragraphs.",
        ),
        ("user", "Question: {question}"),
    ]
)

# 3) The model. ChatOllama sends our messages to the Ollama app running
#    in the background (http://localhost:11434).
#    temperature: 0 = same, focused answer every time; higher = more variety.
llm = ChatOllama(model="gemma3:1b", temperature=0.3)

# 4) The output parser turns the model's reply (an AIMessage) into plain text.
output_parser = StrOutputParser()

# 5) The chain: prompt -> model -> parser, joined with the | (pipe) symbol.
chain = prompt | llm | output_parser

# 6) The web page.
st.title("LangChain Demo With Gemma 3 (Ollama)")
st.caption("Runs fully on your own computer. Free, no API key needed.")

question = st.text_input("What question do you have in mind?")

# Streamlit re-runs this whole file every time the user types something.
# So we only call the model when there is a question in the box.
if question:
    # chain.stream() gives the answer piece by piece (like ChatGPT typing).
    # st.write_stream() shows each piece on the page as soon as it arrives.
    st.write_stream(chain.stream({"question": question}))
