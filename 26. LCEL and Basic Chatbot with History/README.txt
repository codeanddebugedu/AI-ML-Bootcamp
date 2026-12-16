LECTURE 28: CHATBOTS WITH MEMORY + VECTOR STORES AND RETRIEVERS
===============================================================

FILES
  1_chatbot_with_memory.ipynb        Chatbot that remembers: create_agent + InMemorySaver + thread_id,
                                     system prompt, reply language, trimming, summarising, streaming
  2_vectorstore_and_retriever.ipynb  Documents, Chroma vector store, retrievers and a small RAG chain
                                     (sample data: Indian street food)
  chatbot_app.py                     Streamlit chat app with memory, language choice and "New chat"
  requirements.txt                   Every package for the course so far
  env_template.txt                   Rename to .env and paste your keys

ONE-TIME SETUP
  1. Activate your venv, then:   pip install -r requirements.txt
  2. You need GROQ_API_KEY in .env (free: console.groq.com -> API Keys). Other keys are optional.

RUN
  Notebooks: open in VS Code, pick your venv as the kernel, run cells top to bottom.
  App:       streamlit run chatbot_app.py      (from inside this folder)

GOOD TO KNOW
  * Memory lives in InMemorySaver, so it is lost when the notebook kernel or the app restarts.
    Real apps use a database checkpointer (for example PostgresSaver).
  * Same thread_id = same conversation. "New chat" in the app makes a new thread_id.
  * The first run of notebook 2 downloads the free embedding model (about 90 MB).
  * Older tutorials use RunnableWithMessageHistory / ChatMessageHistory. Those are deprecated
    in LangChain 1.x; these files use the current way from the LangChain docs:
    docs.langchain.com/oss/python/langchain/short-term-memory

COMMON PROBLEMS
  401 / invalid API key          -> check GROQ_API_KEY in .env
  model_decommissioned           -> Groq retired the model; pick one at console.groq.com/docs/models
  10 documents instead of 5      -> you created the vector store without ids=; use the cell as given
  "File does not exist"          -> cd into this folder before running streamlit
