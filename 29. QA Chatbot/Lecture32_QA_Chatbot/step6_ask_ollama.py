# =====================================================================
#  STEP 6: ask a free model on your own computer (only the terminal)
#
#  FIRST:  install Ollama from ollama.com, then run:
#              ollama pull gemma3:1b
#  RUN:    python step6_ask_ollama.py
#
#  No API key. No internet needed after the download.
#  This is the same as step 3. Only the model (PART 2) is different.
# =====================================================================

from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate
from langchain_ollama import ChatOllama

# ---------- PART 1: The prompt (same as step 3) ----------
prompt = ChatPromptTemplate.from_messages([
    ("system", "You are a friendly teacher. Answer in simple words."),
    ("user", "{question}"),
])

# ---------- PART 2: The model (CHANGED) ----------
# ChatOpenAI is now ChatOllama, and there is no api_key
model = ChatOllama(
    model="gemma3:1b",
    temperature=0.7,
    num_predict=300,   # same as max_tokens, Ollama just uses another name
)

# ---------- PART 3: The parser (same as step 3) ----------
parser = StrOutputParser()

# ---------- PART 4: The chain (same as step 3) ----------
chain = prompt | model | parser

# ---------- PART 5: Ask the question (same as step 3) ----------
question = "What is machine learning?"
answer = chain.invoke({"question": question})

print(f"Question: {question}")
print(f"Answer: {answer}")
