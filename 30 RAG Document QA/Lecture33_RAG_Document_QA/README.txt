RAG DOCUMENT Q&A WITH GROQ
==========================

You will build "College Helper": a web page that answers questions about a
college, using only the PDF files in the "documents" folder.

The college is made up. That is on purpose: no AI has seen these rules before,
so a correct answer can only come from the PDFs.

Open the files in order. Each one adds ONE new thing.

  FILE                         WHAT YOU LEARN                     KEYS NEEDED
  step1_read_pdf.py            read text from PDFs                none
  step2_split.py               cut the text into chunks           none
  step3_search.py              vectors and search                 OpenAI
  step4_ask_groq.py            full RAG, in the terminal          OpenAI, Groq
  step5_rag_app.py             the web page                       OpenAI, Groq
  step6_free_with_ollama.py    the same page, free vectors        Groq

  extras/extra1_upload_pdf.py      ask about your own PDF         OpenAI, Groq
  extras/extra2_save_vectors.py    embed only once                OpenAI, Groq
  extras/extra3_chat_memory.py     follow-up questions            OpenAI, Groq


SETUP WITH UV (do this once)
----------------------------
Open a terminal in this folder and run these one by one:

  uv init
  uv venv
  .venv\Scripts\activate            (Mac or Linux:  source .venv/bin/activate)
  uv add -r requirements.txt

SETUP WITH PIP (if you don't use uv)
------------------------------------
  python -m venv .venv
  .venv\Scripts\activate            (Mac or Linux:  source .venv/bin/activate)
  pip install -r requirements.txt

You need Python 3.11 or newer.

Then copy env_template.txt, name the copy .env and put your keys in it.
  Groq key (free):     console.groq.com/keys
  OpenAI key:          platform.openai.com/api-keys


HOW TO RUN
----------
  Steps 1 to 4 are normal Python files:
      python step1_read_pdf.py

  Steps 5, 6 and the extras are web pages:
      streamlit run step5_rag_app.py

  For the extras, go into their folder first:
      cd extras
      streamlit run extra1_upload_pdf.py

  To stop a web page, press Ctrl + C in the terminal.


QUESTIONS TO TRY
----------------
  What is the late fine in the library?
  When does the hostel gate close on Saturday?
  How much attendance do I need for the final exam?
  Can I keep an electric kettle in my room?
  Who won the cricket World Cup in 2011?        (not in the PDFs)


COMMON PROBLEMS
---------------
"Pages found: 0"                Run the file from this folder, so that Python
                                can find the "documents" folder.
The text of a PDF is empty      It is a scanned PDF (only pictures). pypdf
                                can't read pictures.
"Invalid API Key"               Check .env. The file name must be exactly .env
"insufficient_quota"            Your OpenAI account has no credit. Use step 6.
"rate_limit_exceeded" (429)     The free Groq plan has a limit for each minute.
                                Wait one minute and ask again.
"Connection refused" (step 6)   Ollama is not running. Open the Ollama app.
"model ... not found" (step 6)  Run:  ollama pull embeddinggemma
Old answers after you change    In extra 2, delete the file vectors.json.
a PDF
