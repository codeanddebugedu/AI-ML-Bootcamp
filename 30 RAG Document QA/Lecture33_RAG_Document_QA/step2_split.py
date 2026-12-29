# =====================================================================
#  STEP 2: cut the pages into small pieces, called chunks
#
#  RUN:  python step2_split.py          (no key needed)
# =====================================================================

from pathlib import Path

from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter
from pypdf import PdfReader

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

# ---------- PART 2: Cut the pages into chunks (NEW) ----------
splitter = RecursiveCharacterTextSplitter(
    chunk_size=500,  # each chunk has at most 500 letters
    chunk_overlap=100,  # two neighbours can share up to 100 letters
)
chunks = splitter.split_documents(pages)

# one_chunk = chunks[3]

print(f"Pages: {len(pages)}")
print(f"Chunks: {len(chunks)}")
# print(f"One chunk came from: {one_chunk.metadata}")
# print(f"Its text: {one_chunk.page_content}")
