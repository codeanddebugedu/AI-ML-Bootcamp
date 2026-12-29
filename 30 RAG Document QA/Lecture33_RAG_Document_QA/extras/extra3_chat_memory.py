# =====================================================================
#  EXTRA 3: a chat that understands follow-up questions
#
#  TRY:   "How many books can I borrow?"
#  THEN:  "And what if I lose one?"
#
#  THE IDEA: "what if I lose one?" is not clear without the chat. So we
#  first ask the AI to rewrite it as a full question, and then search.
#
#  RUN:    streamlit run extra3_chat_memory.py
#  NEEDS:  OPENAI_API_KEY and GROQ_API_KEY in your .env file
# =====================================================================

from pathlib import Path

import streamlit as st
from dotenv import load_dotenv
from langchain_core.documents import Document
from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.vectorstores import InMemoryVectorStore
from langchain_groq import ChatGroq
from langchain_openai import OpenAIEmbeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter
from pypdf import PdfReader

load_dotenv()


# ---------- PART 1: Get the documents ready (same as step 5) ----------
def make_store():
    # Read the PDFs. ".." means the folder above this one
    pages = []
    for file in sorted(Path("../documents").glob("*.pdf")):
        reader = PdfReader(file)
        for number, page in enumerate(reader.pages, start=1):
            document = Document(
                page_content=page.extract_text(),
                metadata={"file": file.name, "page": number},
            )
            pages.append(document)

    # Cut the pages into chunks
    splitter = RecursiveCharacterTextSplitter(chunk_size=500, chunk_overlap=100)
    chunks = splitter.split_documents(pages)

    # Save the chunks as vectors
    embeddings = OpenAIEmbeddings(model="text-embedding-3-small")
    store = InMemoryVectorStore(embeddings)
    store.add_documents(chunks)
    return store


# ---------- PART 2: Two prompts, so two chains ----------
model = ChatGroq(model="openai/gpt-oss-20b")
parser = StrOutputParser()

# Chain 1 turns a follow-up into a full question (NEW)
rewrite_prompt = ChatPromptTemplate.from_template("""
Here is a chat:
{history}

New question: {question}

Rewrite the new question so that it makes sense without the chat.
Reply with the question only.
""")
rewrite_chain = rewrite_prompt | model | parser

# Chain 2 answers the question (same as step 5)
answer_prompt = ChatPromptTemplate.from_template("""
Answer the question using only the context below.
If the answer is not in the context, say: I can't find that in the documents.

Context:
{context}

Question: {question}
""")
answer_chain = answer_prompt | model | parser

# ---------- PART 3: Things to remember ----------
st.title("College Helper Chat")

if "store" not in st.session_state:
    with st.spinner("Reading the documents..."):
        st.session_state.store = make_store()

if "messages" not in st.session_state:
    st.session_state.messages = []

# Shorter names for the same things
store = st.session_state.store
messages = st.session_state.messages

# ---------- PART 4: Show the old messages ----------
for message in messages:
    with st.chat_message(message["role"]):
        st.write(message["content"])

# ---------- PART 5: A new question ----------
question = st.chat_input("Ask about the college")

if question:
    with st.chat_message("user"):
        st.write(question)

    if len(messages) == 0:
        # The first question is already clear
        full_question = question
    else:
        # Join the last 4 messages into one text, then rewrite the question
        history = ""
        for message in messages[-4:]:
            role = message["role"]
            content = message["content"]
            history = history + f"{role}: {content}\n"

        full_question = rewrite_chain.invoke({"history": history, "question": question})

    # 1) RETRIEVE
    found = store.similarity_search(full_question, k=3)

    # 2) AUGMENT
    context = ""
    for chunk in found:
        context = context + chunk.page_content + "\n\n"

    # 3) GENERATE
    answer = answer_chain.invoke({"context": context, "question": full_question})

    with st.chat_message("assistant"):
        st.write(answer)
        st.caption(f"Searched for: {full_question}")

    # Save both messages for next time
    messages.append({"role": "user", "content": question})
    messages.append({"role": "assistant", "content": answer})
