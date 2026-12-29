# =====================================================================
#  STEP 4: full RAG in the terminal. Groq writes the answer.
#
#  RUN:    python step4_ask_groq.py
#  NEEDS:  OPENAI_API_KEY and GROQ_API_KEY in your .env file
# =====================================================================

from pathlib import Path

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

# ---------- PART 3: Save the chunks as vectors (same as step 3) ----------
embeddings = OpenAIEmbeddings(model="text-embedding-3-small")
store = InMemoryVectorStore(embeddings)
store.add_documents(chunks)

# ---------- PART 4: The prompt, the model and the chain (NEW) ----------
# No f before the text: LangChain fills {context} and {question}, not Python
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

# ---------- PART 5: Ask WITHOUT our documents ----------
question = "What is the late fine in the library?"
reply = model.invoke(question)

print("WITHOUT our documents:")
print(f"Question: {question}")
print(f"Answer: {reply.text}")
print("-" * 60)

# ---------- PART 6: Ask WITH our documents = RAG (NEW) ----------
questions = [
    "What is the late fine in the library?",
    "Who won the cricket World Cup in 2011?",   # not in our documents
]

print("WITH our documents (RAG):")

for question in questions:
    # 1) RETRIEVE: find the best 3 chunks
    found = store.similarity_search(question, k=3)

    # 2) AUGMENT: join the chunks into one text
    context = ""
    for chunk in found:
        context = context + chunk.page_content + "\n\n"

    # 3) GENERATE: Groq writes the answer
    answer = chain.invoke({"context": context, "question": question})

    print(f"Question: {question}")
    print(f"Answer: {answer}")
    print("-" * 60)
