# =====================================================================
#  4. rag_chat_app.py: chat with the IPL Wikipedia page
#
#  This is the chatbot from notebook 3, as a web page. It:
#    * answers from the IPL article     (a search tool)
#    * understands words like "they"    (memory)
#    * shows the answer word by word    (streaming, Extra 1 in notebook 3)
#    * shows where the answer came from (sources, Extra 2 in notebook 3)
#
#  RUN (in a terminal, inside this folder):
#      streamlit run "4. rag_chat_app.py"
#
#  Needs OPENAI_API_KEY in your .env file.
#  The first start can take about a minute.
#
#  ONE THING TO KNOW ABOUT STREAMLIT
#  Streamlit runs this WHOLE file again, top to bottom, every time you send
#  a message or click a button. Normal variables are lost each time.
#  So we use two things to keep what we need:
#    * @st.cache_resource  -> keeps slow things (the retriever, the agent)
#    * st.session_state    -> keeps things that belong to one user (their chat)
# =====================================================================

import uuid

import requests
import streamlit as st
from bs4 import BeautifulSoup
from dotenv import load_dotenv
from langchain.agents import create_agent
from langchain.tools import tool
from langchain_chroma import Chroma
from langchain_core.documents import Document
from langchain_openai import ChatOpenAI, OpenAIEmbeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langgraph.checkpoint.memory import InMemorySaver

load_dotenv()  # read the .env file

URL = "https://en.wikipedia.org/wiki/Indian_Premier_League"

SYSTEM_PROMPT = """You are an assistant that answers questions about the Indian Premier League (IPL).
Always use the search_ipl tool to find information before answering.
Answer only from the search results. If the answer is not there, say you don't know.
Use three sentences maximum and keep the answer concise."""


# ---------- PART 1: Get the IPL page ready for searching ----------
# Same as Part A of notebook 3.
@st.cache_resource(show_spinner="Reading the IPL Wikipedia page...")
def build_retriever():
    # Download the page and find the main article
    headers = {"User-Agent": "genai-course/1.0 (learning project)"}
    html = requests.get(URL, headers=headers, timeout=30).text
    article = BeautifulSoup(html, "html.parser").find(id="mw-content-text")

    # Remove the little reference numbers, like [12]
    for number in article.find_all("sup"):
        number.decompose()

    # Collect the paragraphs, and skip the very short ones
    paragraphs = []
    for p in article.find_all("p"):
        paragraph = p.get_text().strip()
        if len(paragraph) > 40:
            paragraphs.append(paragraph)
    page = Document(page_content="\n\n".join(paragraphs), metadata={"source": URL})

    # Cut the page into chunks and number them
    splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=200)
    chunks = splitter.split_documents([page])
    ids = []
    for i, chunk in enumerate(chunks):
        chunk.metadata["chunk"] = i
        ids.append(f"ipl-{i}")

    # Store the chunks, and return a retriever that finds the best 4
    embeddings = OpenAIEmbeddings(model="text-embedding-3-small")
    vectorstore = Chroma.from_documents(
        chunks, embedding=embeddings, collection_name="ipl_app", ids=ids
    )
    return vectorstore.as_retriever(search_kwargs={"k": 4})


# ---------- PART 2: Build the agent ----------
# Same as Part C of notebook 3: model + search tool + rules + memory.
@st.cache_resource
def build_agent():
    retriever = build_retriever()

    # This tool returns TWO things:
    #   1. content  -> the text the model reads
    #   2. artifact -> extra data for our web page (the model never sees it)
    @tool(response_format="content_and_artifact")
    def search_ipl(query: str):
        """Search the Wikipedia article about the Indian Premier League (IPL).
        Use this for any question about the IPL: teams, titles, seasons, players, money, history.
        The query must be a complete, standalone question: replace words like
        'they', 'it' or 'that' with what they refer to in the conversation."""
        content = ""
        chunks = []
        for doc in retriever.invoke(query):
            number = doc.metadata["chunk"]
            content = content + f"[chunk {number}]\n{doc.page_content}\n\n"
            chunks.append({"number": number, "text": doc.page_content})

        artifact = {"query": query, "chunks": chunks}
        return content, artifact

    model = ChatOpenAI(
        model="gpt-5.4-mini",
        reasoning_effort="low",
        use_responses_api=True,  # OpenAI's newer API: lets us use tools + reasoning together
    )
    return create_agent(
        model=model,
        tools=[search_ipl],
        system_prompt=SYSTEM_PROMPT,
        checkpointer=InMemorySaver(),
    )


agent = build_agent()


# ---------- PART 3: Remember this user's chat ----------
# thread_id -> tells the AGENT which conversation this is (its memory)
# chat      -> a simple list of messages that WE draw on the page
def start_new_chat():
    st.session_state.thread_id = str(uuid.uuid4())  # a random, unique id
    st.session_state.chat = []


if "chat" not in st.session_state:  # only true the first time
    start_new_chat()


# ---------- PART 4: Draw the page ----------
def show_sources(searches):
    """Show what the bot searched for, and the chunks it found."""
    for search in searches:
        with st.expander(f"Sources: {search['query']}"):
            for chunk in search["chunks"]:
                st.markdown(f"**Chunk {chunk['number']}**: {chunk['text'][:300]}...")


with st.sidebar:
    st.header("IPL Q&A")
    st.write(
        "Ask anything about the IPL. Then try a follow-up, like *How many titles have they won?*"
    )
    if st.button("New chat"):
        start_new_chat()
    st.caption(f"Source: {URL}")

st.title("Chat with the IPL page")

# Draw all the old messages again (remember: the whole file runs again)
for message in st.session_state.chat:
    with st.chat_message(message["role"]):
        st.markdown(message["text"])
        show_sources(message["searches"])


# ---------- PART 5: Answer a new question ----------
question = st.chat_input("Ask about the IPL...")

if question:  # empty until the user sends something
    # 1. Show the question and save it
    with st.chat_message("user"):
        st.markdown(question)
    st.session_state.chat.append({"role": "user", "text": question, "searches": []})

    # 2. Ask the agent, and show the answer while it is being written
    config = {"configurable": {"thread_id": st.session_state.thread_id}}
    new_message = {"role": "user", "content": question}
    answer = ""
    searches = []

    with st.chat_message("assistant"):
        box = st.empty()  # an empty box that we fill again and again

        for piece, info in agent.stream(
            {"messages": [new_message]}, config, stream_mode="messages"
        ):
            if piece.type == "tool":  # a search result
                if piece.artifact:
                    searches.append(piece.artifact)
            elif piece.text:  # a piece of the answer
                answer = answer + piece.text
                box.markdown(answer)

        show_sources(searches)

    # 3. Save the answer, so it is drawn again next time
    st.session_state.chat.append(
        {"role": "assistant", "text": answer, "searches": searches}
    )
