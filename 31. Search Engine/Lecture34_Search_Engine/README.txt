SEARCH ENGINE WITH TOOLS AND AGENTS
===================================

You will build "Search Assistant": a chat page where an AI decides by itself
where to search. It can use Wikipedia, research papers, the web and our
college handbook.

Open the files in order. Each one adds ONE new thing.

  FILE                         WHAT YOU LEARN                  KEYS NEEDED
  step1_wikipedia_tool.py      write your first tool           none
  step2_two_more_tools.py      research papers and web         Tavily
  step3_college_tool.py        a private tool (RAG)            OpenAI
  step4_agent.py               the agent picks a tool          all three
  step5_search_app.py          the chat page                   all three

  Extras (after step 5)
  extra1_more_tools.py         weather and calculator          Groq
  extra2_sources.py            links under each answer         all three
  deploy_app/                  put the app online for free     typed on the page

The later files import the earlier ones, so keep them all in one folder.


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
  Groq (free):      console.groq.com/keys
  Tavily (free):    tavily.com
  OpenAI:           platform.openai.com/api-keys

No OpenAI key? Skip step 3. In step4_agent.py, delete the two lines marked
(college). Everything else works.


HOW TO RUN
----------
  Steps 1 to 4 and extra 1:    python step1_wikipedia_tool.py
  Step 5 and extra 2:          streamlit run step5_search_app.py
  To stop a web page, press Ctrl + C in the terminal.


QUESTIONS TO TRY
----------------
  Who built the Taj Mahal?                        (Wikipedia)
  What is the paper 1706.03762 about?             (arXiv)
  What is the latest news about ISRO?             (web)
  What is the late fine in our college library?   (college handbook)


PUT IT ONLINE (free)
--------------------
  1. Test it first:   cd deploy_app    then    streamlit run app.py
  2. Create a new PUBLIC repository on github.com
  3. Add file, then Upload files. Upload ONLY these three:
        app.py     tools.py     requirements.txt
     NEVER upload your .env file.
  4. Go to share.streamlit.io, sign in with GitHub and click "Create app".
  5. Pick your repository, the branch (main) and the file app.py, and deploy.
  Every visitor types their own Groq and Tavily keys.


COMMON PROBLEMS
---------------
"Something went wrong" on       Look in the terminal. The real error is printed
the page                        there. Most of the time it is a wrong key or the
                                free Groq limit (429). Wait one minute.
"No module named step1_..."     Run the file from this folder, and don't rename
                                the step files.
"Wikipedia is busy"             Too many requests from your network. Wait a
                                little. The agent can use another tool.
The agent picks a strange       Make the description (the text in triple quotes)
tool                            of that tool clearer.
"insufficient_quota"            No OpenAI credit. Remove the college tool.
