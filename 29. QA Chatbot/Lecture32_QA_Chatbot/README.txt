END TO END Q&A CHATBOT
======================

You will build "Doubt Solver": a web page where you ask a question and an AI
answers. First with OpenAI, then with a free model on your own computer.

Open the files in order. Each one adds ONE new thing.

  FILE                         WHAT YOU LEARN                        KEY NEEDED
  step1_hello_streamlit.py     make a web page                       none
  step2_sidebar.py             add settings in a sidebar             none
  step3_ask_openai.py          ask OpenAI, in the terminal           OpenAI (.env)
  step4_openai_chatbot.py      the full app = step 2 + step 3        OpenAI (on the page)
  step 5 (no file)             see every question in LangSmith       LangSmith (.env)
  step6_ask_ollama.py          ask a free local model                none
  step7_ollama_chatbot.py      the full app with Ollama              none

  extras/                      streaming, chat memory, going online  OpenAI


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

Don't name your project folder "streamlit" or "langchain". uv will refuse it,
because it is the same name as a library. Use a name like "my-qa-chatbot".


HOW TO RUN
----------
  Steps 1, 2, 4, 7 and the extras are web pages:
      streamlit run step1_hello_streamlit.py
  Steps 3 and 6 are normal Python files:
      python step3_ask_openai.py

  To stop a web page, press Ctrl + C in the terminal.


STEP 5: TRACKING WITH LANGSMITH (no new code)
---------------------------------------------
  1. Sign in at smith.langchain.com and create an API key.
  2. Create an agent there, with the ID  qa-chatbot
  3. In .env, add your key and change LANGSMITH_TRACING to "true".
  4. Stop the app with Ctrl + C, run step 4 again and ask a question.
  5. In LangSmith, open the agent, then Tracing.


STEPS 6 AND 7: OLLAMA
---------------------
  1. Install Ollama from  ollama.com
  2. Download two small models:
        ollama pull gemma3:1b           (about 806 MB)
        ollama pull llama3.2:1b         (about 1.3 GB)
  3. Run step 6, then step 7.


COMMON PROBLEMS
---------------
"streamlit is not recognized"      .venv is not switched on. Activate it again.
"missing ScriptRunContext"         You used "python". Use "streamlit run ..."
"Incorrect API key provided"       Check the key. Copy it again, without spaces.
"insufficient_quota"               Your OpenAI account has no credit.
The answer stops in the middle     Move the Max tokens slider to the right.
"Connection refused"               Ollama is not running. Open the Ollama app.
"model ... not found"              Download it first: ollama pull gemma3:1b
You see an old page                An older app is still running. Stop it with
                                   Ctrl + C in its terminal.
