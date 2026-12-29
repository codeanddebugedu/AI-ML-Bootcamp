# =====================================================================
#  STEP 6: the same app without OpenAI. Ollama makes the vectors, free.
#
#  FIRST:  install Ollama from ollama.com, then run:
#              ollama pull embeddinggemma
#  RUN:    streamlit run step6_free_with_ollama.py
#  NEEDS:  only GROQ_API_KEY in your .env file
#
#  Only two lines are different from step 5. Look for CHANGED.
# =====================================================================

import time
from pathlib import Path

import streamlit as st
from dotenv import load_dotenv
from langchain_core.documents import Document
from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.vectorstores import InMemoryVectorStore
from langchain_groq import ChatGroq
from langchain_ollama import OllamaEmbeddings   # CHANGED
from langchain_text_splitters import RecursiveCharacterTextSplitter
from pypdf import PdfReader

load_dotenv()


# ---------- PART 1: Get the documents ready (steps 1, 2 and 3) ----------
# This is a function, so it runs only when we call it in PART 3
def make_store():
    # Read the PDFs
    pages = []
    for file in sorted(Path("documents").glob("*.pdf")):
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
    embeddings = OllamaEmbeddings(model="embeddinggemma")   # CHANGED
    store = InMemoryVectorStore(embeddings)
    store.add_documents(chunks)
    return store


# ---------- PART 2: The prompt, the model and the chain (same as step 4) ----------
prompt = ChatPromptTemplate.from_template("""
Answer the question using only the context below.
If the answer is not in the context, say: I can't find that in the documents.

Context:
{context}

Question: {question}
""")

model = ChatGroq(model="openai/gpt-oss-20b")
parser = StrOutputParser()

chain = prompt | model | parser

# ---------- PART 3: Button 1, read the documents ----------
st.title("College Helper")
st.write("Ask anything about the student handbook and the hostel rules.")

if st.button("Read the documents"):
    with st.spinner("Reading..."):
        # Streamlit runs this file again after every click.
        # session_state keeps the store, so we read the PDFs only once
        st.session_state.store = make_store()

if "store" in st.session_state:
    st.success("The documents are ready.")

# ---------- PART 4: Button 2, ask a question ----------
question = st.text_input("Your question:")

if st.button("Ask"):

    if "store" not in st.session_state:
        st.warning("Please click 'Read the documents' first.")

    elif question == "":
        st.warning("Please type a question.")

    else:
        start = time.time()

        # 1) RETRIEVE
        store = st.session_state.store
        found = store.similarity_search(question, k=3)

        # 2) AUGMENT
        context = ""
        for chunk in found:
            context = context + chunk.page_content + "\n\n"

        # 3) GENERATE
        answer = chain.invoke({"context": context, "question": question})

        seconds = round(time.time() - start, 1)

        st.write(answer)
        st.caption(f"Answered in {seconds} seconds")

        # A box that opens on click, to show where the answer came from
        with st.expander("See the chunks we used"):
            for chunk in found:
                file_name = chunk.metadata["file"]
                page_number = chunk.metadata["page"]

                st.write(f"**{file_name}, page {page_number}**")
                st.write(chunk.page_content)
                st.divider()
