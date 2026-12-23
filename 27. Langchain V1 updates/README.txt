LANGCHAIN V1: AGENTS, TOOLS, MESSAGES, STRUCTURED OUTPUT, MIDDLEWARE
====================================================================

FILES (do them in this order)
  1_first_agent.ipynb           Build an agent with one tool
  2_models_stream_batch.ipynb   OpenAI, Gemini and Groq; streaming; batch
  3_tools.ipynb                 What really happens when a model uses a tool
  4_messages.ipynb              System, human, AI and tool messages
  5_structured_output.ipynb     Pydantic, TypedDict and dataclass
  6_middleware.ipynb            Summarise long chats; ask a human first

  extras/  (optional, after the six notebooks)
    extras.ipynb                Real weather tool, your own middleware, more middleware
    email_approval_app.py       Web app with Approve, Edit and Reject
    requirements_extras.txt     Two extra packages

SETUP WITH uv
  1. Install uv
       Windows (PowerShell):
         powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
       Mac or Linux:
         curl -LsSf https://astral.sh/uv/install.sh | sh
     Then close the terminal and open a new one.
  2. Open this folder in VS Code and open a terminal in it.
     (Do not name the folder "langchain". It would clash with the package.)
  3. uv init
  4. uv venv
  5. Activate:   Windows: .venv\Scripts\activate      Mac or Linux: source .venv/bin/activate
  6. uv add -r requirements.txt
  7. Rename env_template.txt to .env and paste your OpenAI key.

SETUP WITH pip (if you prefer it)
  python -m venv .venv
  activate it (same as step 5)
  pip install -r requirements.txt

RUN
  Notebooks: open one in VS Code, choose the .venv kernel, press Shift + Enter.
  Web app:   cd extras
             streamlit run email_approval_app.py

COMMON PROBLEMS
  "uv is not recognized"            Close the terminal and open a new one.
  OPENAI_API_KEY: MISSING           The file must be called .env and be in this folder.
  401 error                         The key is wrong. Copy it again.
  insufficient_quota                Your OpenAI account has no credit. Add some in Billing.
  ModuleNotFoundError               The notebook uses the wrong kernel. Choose .venv.
