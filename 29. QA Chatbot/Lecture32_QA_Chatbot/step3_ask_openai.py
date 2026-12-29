# =====================================================================
#  STEP 3: ask OpenAI a question (no web page, only the terminal)
#
#  RUN:    python step3_ask_openai.py
#  NEEDS:  OPENAI_API_KEY in your .env file
# =====================================================================

import os

from dotenv import load_dotenv
from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate
from langchain_openai import ChatOpenAI

# Read the .env file, then take the OpenAI key from it
load_dotenv()
api_key = os.getenv("OPENAI_API_KEY")

# ---------- PART 1: The prompt (what we say to the AI) ----------
# system = how the AI should behave
# user   = what the user asks. {question} is a blank that we fill later
# (no f before "{question}", because LangChain fills this blank, not Python)
prompt = ChatPromptTemplate.from_messages([
    ("system", "You are a friendly teacher. Answer in simple words."),
    ("user", "{question}"),
])

# ---------- PART 2: The model (the AI that answers) ----------
model = ChatOpenAI(
    model="gpt-6-luna",
    api_key=api_key,
    temperature=0.7,
    max_tokens=300,
    reasoning_effort="none",   # GPT-6 needs this when we use temperature
)

# ---------- PART 3: The parser (keeps only the answer text) ----------
# The model sends back the answer plus extra details. We want only the text
parser = StrOutputParser()

# ---------- PART 4: The chain (joins the 3 parts) ----------
# Read the | sign as "then":  prompt, then model, then parser
chain = prompt | model | parser

# ---------- PART 5: Ask the question ----------
# invoke = run the chain. Our question goes into the {question} blank
question = "What is machine learning?"
answer = chain.invoke({"question": question})

print(f"Question: {question}")
print(f"Answer: {answer}")
