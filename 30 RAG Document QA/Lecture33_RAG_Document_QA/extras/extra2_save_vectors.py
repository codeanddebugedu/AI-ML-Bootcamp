# =====================================================================
#  EXTRA 2: save the vectors in a file, so we make them only once
#
#  Same as step 5, but there is no "Read the documents" button.
#  The first start makes the file vectors.json. After that, the app
#  opens this file and is ready at once.
#  Look for the word CHANGED.
#
#  RUN:    streamlit run extra2_save_vectors.py
#  NEEDS:  OPENAI_API_KEY and GROQ_API_KEY in your .env file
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
from langchain_openai import OpenAIEmbeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter
from pypdf import PdfReader

load_dotenv()

# CHANGED: this is outside the function, because PART 3 needs it too
embeddings = OpenAIEmbeddings(model="text-embedding-3-small")


# ---------- PART 1: Get the documents ready ----------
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
    store = InMemoryVectorStore(embeddings)
    store.add_documents(chunks)
    return store


# ---------- PART 2: The prompt, the model and the chain ----------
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

# ---------- PART 3: Open the saved vectors, or make them (CHANGED) ----------
st.title("College Helper")
st.write("Ask anything about the student handbook and the hostel rules.")

# If you change your PDFs, delete this file
saved_file = "vectors.json"

if "store" not in st.session_state:
    with st.spinner("Getting the documents ready..."):

        if Path(saved_file).exists():
            # The file is there, so just open it
            store = InMemoryVectorStore.load(saved_file, embeddings)
        else:
            # First time: make the vectors, then save them in the file
            store = make_store()
            store.dump(saved_file)

        st.session_state.store = store

# ---------- PART 4: Ask a question ----------
question = st.text_input("Your question:")

if st.button("Ask"):

    if question == "":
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

        with st.expander("See the chunks we used"):
            for chunk in found:
                file_name = chunk.metadata["file"]
                page_number = chunk.metadata["page"]

                st.write(f"**{file_name}, page {page_number}**")
                st.write(chunk.page_content)
                st.divider()
