# =====================================================================
#  STEP 3: turn the chunks into vectors and search them
#
#  RUN:    python step3_search.py
#  NEEDS:  OPENAI_API_KEY in your .env file
# =====================================================================

from pathlib import Path

from dotenv import load_dotenv
from langchain_core.documents import Document
from langchain_core.vectorstores import InMemoryVectorStore
from langchain_openai import OpenAIEmbeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter
from pypdf import PdfReader

load_dotenv()   # reads the keys from the .env file

# ---------- PART 1: Read the PDFs (same as step 1) ----------
pages = []

for file in sorted(Path("documents").glob("*.pdf")):
    reader = PdfReader(file)
    for number, page in enumerate(reader.pages, start=1):
        document = Document(
            page_content=page.extract_text(),
            metadata={"file": file.name, "page": number},
        )
        pages.append(document)

# ---------- PART 2: Cut the pages into chunks (same as step 2) ----------
splitter = RecursiveCharacterTextSplitter(chunk_size=500, chunk_overlap=100)
chunks = splitter.split_documents(pages)

# ---------- PART 3: Save the chunks as vectors (NEW) ----------
# A vector is a list of numbers that stands for the meaning of a text
embeddings = OpenAIEmbeddings(model="text-embedding-3-small")

store = InMemoryVectorStore(embeddings)
store.add_documents(chunks)

# ---------- PART 4: Search (NEW) ----------
question = "What is the late fine in the library?"

# k=3 means: give me the 3 chunks closest in meaning to the question
found = store.similarity_search(question, k=3)

for chunk in found:
    print(f"From: {chunk.metadata}")
    print(f"Text: {chunk.page_content}")
    print("-" * 60)
