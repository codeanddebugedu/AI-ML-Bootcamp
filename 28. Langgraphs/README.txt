BUILDING AI AGENTS WITH LANGGRAPH
=================================

Open the files in number order. Each one adds ONE new idea.

  FILE                          WHAT YOU LEARN                      KEYS NEEDED
  01_first_graph.ipynb          state, nodes, edges                 none
  02_choose_a_path.ipynb        a graph that decides                none
  03_basic_chatbot.ipynb        put an LLM in a node                OpenAI
  04_chatbot_with_tools.ipynb   let the model use tools             OpenAI
  05_react_agent.ipynb          loop until the job is done          OpenAI
  06_web_search_agent.ipynb     search the web                      OpenAI, Tavily
  07_memory.ipynb               remember the conversation           OpenAI
  08_streaming.ipynb            see results while it runs           OpenAI
  09_human_in_the_loop.ipynb    pause and ask a person              OpenAI (part B)
  10_studio/                    look inside with LangSmith          OpenAI, LangSmith
  11_mcp/                       get tools from MCP servers          OpenAI (steps 2, 3)
  12_agent_team.ipynb           three agents in a fixed order       OpenAI
  13_supervisor.ipynb           a boss agent decides the order      OpenAI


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

IMPORTANT: don't name your project folder "langgraph" or "langchain".
uv will refuse it, because it is the same name as the library.
Use something like "my-langgraph-project".

THEN:
  1. Copy env_template.txt, name the copy .env and put your keys in it.
  2. Open a notebook in VS Code and choose the .venv kernel (top right).


STEP 10: LANGSMITH STUDIO
-------------------------
In your .env file, add your LangSmith key and change LANGSMITH_TRACING to "true".
LANGSMITH_AGENT_ID must be the ID of an agent you created in LangSmith.

  cd 10_studio
  langgraph dev

Your browser opens Studio. Press Ctrl + C in the terminal to stop.


STEP 11: MCP
------------
These are .py files. Run them in a terminal, not in a notebook.

  cd 11_mcp
  python step1_list_tools.py
  python step2_agent.py

  Step 3 needs TWO terminals (activate .venv in both):
  Terminal 1:  python weather_server.py
  Terminal 2:  python step3_two_servers.py

You may see "LangChainBetaWarning". It is not an error. It means the
MCP part of LangChain is new and may still change.


COMMON PROBLEMS
---------------
"No module named ..."          The .venv kernel is not selected, or the install
                               did not finish.
"Incorrect API key"            Check .env. The file name must be exactly .env
                               and not .env.txt
"insufficient_quota"           Your OpenAI account has no credit.
The graph picture is missing   Drawing it needs internet. The graph still works.
"No checkpointer set"          You used memory or interrupt without
                               compile(checkpointer=InMemorySaver())
"GraphRecursionError"          The graph went round too many times. Check that
                               some path reaches END.
"Connection refused" (step 11) weather_server.py is not running.
