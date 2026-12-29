EXTRAS (do these after step 7)
==============================

  extra1_streaming.py      the answer appears word by word
  extra2_chat_memory.py    a chat screen that remembers earlier messages
  deploy_app/              the app you can put online for free

Run them from inside this folder:
  cd extras
  streamlit run extra1_streaming.py


PUT YOUR APP ONLINE (free)
--------------------------
  1. Test it first:   cd deploy_app    then    streamlit run app.py
  2. Make a free account on github.com and create a new PUBLIC repository.
  3. In the repository: Add file, then Upload files. Upload ONLY these two:
        app.py
        requirements.txt
     NEVER upload your .env file.
  4. Go to share.streamlit.io, sign in with GitHub and click "Create app".
  5. Choose that you already have an app. Then pick your repository, the
     branch (main) and the file app.py
  6. Deploy. After a few minutes you get a link that ends in .streamlit.app

Every visitor types their own OpenAI key, so you don't pay for them.

To change the app later, edit app.py on GitHub. The online app updates by itself.

Step 7 (Ollama) can't go online this way, because the model runs on YOUR
computer and not on Streamlit's.
