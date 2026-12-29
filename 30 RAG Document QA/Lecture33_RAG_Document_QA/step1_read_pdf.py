# =====================================================================
#  STEP 1: read the text from our PDF files
#
#  RUN:  python step1_read_pdf.py          (no key needed)
# =====================================================================

from pathlib import Path

from langchain_core.documents import Document
from pypdf import PdfReader

pages = []


# Go through every PDF in the "documents" folder
for file in sorted(Path("documents").glob("*.pdf")):
    reader = PdfReader(file)

    # Go through every page. enumerate counts the pages for us: 1, 2, 3...
    for number, page in enumerate(reader.pages, start=1):

        # A Document holds the text, and where the text came from
        document = Document(
            page_content=page.extract_text(),
            metadata={"file": file.name, "page": number},
        )
        pages.append(document)

first_page = pages[0]

print(f"Pages found: {len(pages)}")
print(f"Where it came from: {first_page.metadata}")
print(f"First 300 letters: {first_page.page_content[:300]}")
