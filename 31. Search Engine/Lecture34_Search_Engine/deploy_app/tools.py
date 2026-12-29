# =====================================================================
#  The tools for the online app. The same as in steps 1 and 2.
#
#  One difference: the visitor types the Tavily key on the page,
#  so search_web is made by a function that gets the key.
# =====================================================================

import arxiv
import requests
from langchain.tools import tool
from langchain_tavily import TavilySearch


# ---------- TOOL 1: Wikipedia (same as step 1) ----------
@tool
def search_wikipedia(query: str):
    """Search Wikipedia. Good for people, places, history and general topics."""

    settings = {
        "action": "query",
        "format": "json",
        "generator": "search",
        "gsrsearch": query,
        "gsrlimit": 1,
        "prop": "extracts|info",
        "exintro": 1,
        "explaintext": 1,
        "inprop": "url",
    }

    response = requests.get(
        "https://en.wikipedia.org/w/api.php",
        params=settings,
        headers={"User-Agent": "SearchAssistant/1.0 (learning project)"},
        timeout=20,
    )

    if response.status_code != 200:
        return "Wikipedia is busy. Try another tool."

    data = response.json()

    if "query" not in data:
        return "Wikipedia found nothing."

    pages = list(data["query"]["pages"].values())
    page = pages[0]

    title = page["title"]
    text = page["extract"][:800]
    link = page["fullurl"]

    return f"{title}\n{text}\nLink: {link}"


# ---------- TOOL 2: Research papers (same as step 2) ----------
@tool
def search_arxiv(query: str):
    """Search arXiv for research papers. Use a topic, a title or a number like 1706.03762."""

    # Is it a paper number? Then it has a dot, and everything else is digits
    if "." in query and query.replace(".", "").isdigit():
        search = arxiv.Search(id_list=[query])
    else:
        search = arxiv.Search(query=query, max_results=1)

    client = arxiv.Client()
    papers = list(client.results(search))

    if len(papers) == 0:
        return "arXiv found nothing."

    paper = papers[0]
    title = paper.title
    year = paper.published.year
    text = paper.summary[:800]
    link = paper.entry_id

    return f"{title} ({year})\n{text}\nLink: {link}"


# ---------- TOOL 3: The web (CHANGED) ----------
# This function gets the visitor's key, makes the tool with it,
# and gives the finished tool back
def make_search_web(tavily_key):
    tavily = TavilySearch(max_results=3, tavily_api_key=tavily_key)

    @tool
    def search_web(query: str):
        """Search the internet. Good for news, prices, sports and anything recent."""

        found = tavily.invoke({"query": query})

        if len(found["results"]) == 0:
            return "The web search found nothing."

        all_pages = ""
        for page in found["results"]:
            title = page["title"]
            text = page["content"][:400]
            link = page["url"]
            all_pages = all_pages + f"{title}\n{text}\nLink: {link}\n\n"

        return all_pages

    return search_web
