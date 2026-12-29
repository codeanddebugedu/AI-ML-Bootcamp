# =====================================================================
#  EXTRA 1: ask questions about YOUR OWN PDF
#
#  Same as step 5, but the PDFs come from an upload box.
#  Look for the word CHANGED.
#
#  RUN:    streamlit run extra1_upload_pdf.py
#  NEEDS:  OPENAI_API_KEY and GROQ_API_KEY in your .env file
# =====================================================================

import time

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


# ---------- PART 1: Get the documents ready ----------
def make_store(files):   # CHANGED: we give it the uploaded files
    # Read the PDFs
    pages = []
    for file in files:   # CHANGED: uploaded files, not a folder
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

# ---------- PART 3: Upload and read the PDFs ----------
st.title("Chat With Your PDF")

# CHANGED: a box to upload PDFs. It gives us a list of files
files = st.file_uploader("Choose one or more PDFs:", type="pdf", accept_multiple_files=True)

if st.button("Read the documents"):
    if len(files) == 0:   # CHANGED
        st.warning("Please choose a PDF first.")
    else:
        with st.spinner("Reading..."):
            st.session_state.store = make_store(files)   # CHANGED

if "store" in st.session_state:
    st.success("The documents are ready.")

# ---------- PART 4: Ask a question ----------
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

        with st.expander("See the chunks we used"):
            for chunk in found:
                file_name = chunk.metadata["file"]
                page_number = chunk.metadata["page"]

                st.write(f"**{file_name}, page {page_number}**")
                st.write(chunk.page_content)
                st.divider()
