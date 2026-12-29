# =====================================================================
#  STEP 3: our own private tool. It searches the college PDFs.
#
#  This is the RAG project from the last lecture, turned into a tool.
#
#  RUN:    python step3_college_tool.py
#  NEEDS:  OPENAI_API_KEY in your .env file
# =====================================================================

from pathlib import Path

from dotenv import load_dotenv
from langchain.tools import tool
from langchain_core.documents import Document
from langchain_core.vectorstores import InMemoryVectorStore
from langchain_openai import OpenAIEmbeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter
from pypdf import PdfReader

load_dotenv()

# ---------- PART 1: Same as the last lecture ----------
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
embeddings = OpenAIEmbeddings(model="text-embedding-3-small")
store = InMemoryVectorStore(embeddings)
store.add_documents(chunks)


# ---------- PART 2: Put the search inside a tool (NEW) ----------
@tool
def search_college(question: str):
    """Search the college handbook and hostel rules: attendance, exams, library, fees, hostel."""

    found = store.similarity_search(question, k=2)

    # Join the 2 chunks into one text
    all_chunks = ""
    for chunk in found:
        text = chunk.page_content
        file_name = chunk.metadata["file"]
        page_number = chunk.metadata["page"]
        all_chunks = all_chunks + f"{text}\nFrom: {file_name}, page {page_number}\n\n"

    return all_chunks


if __name__ == "__main__":
    result = search_college.invoke("What is the late fine in the library?")
    print(f"Result: {result}")
