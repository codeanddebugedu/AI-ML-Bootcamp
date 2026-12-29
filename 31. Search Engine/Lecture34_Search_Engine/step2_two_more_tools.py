# =====================================================================
#  STEP 2: two more tools
#     search_arxiv   research papers      (no key needed)
#     search_web     the whole internet   (free Tavily key)
#
#  RUN:    python step2_two_more_tools.py
#  NEEDS:  TAVILY_API_KEY in your .env file
# =====================================================================

import arxiv
from dotenv import load_dotenv
from langchain.tools import tool
from langchain_tavily import TavilySearch

load_dotenv()


# ---------- TOOL 1: Research papers ----------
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


# ---------- TOOL 2: The web ----------
@tool
def search_web(query: str):
    """Search the internet. Good for news, prices, sports and anything recent."""

    tavily = TavilySearch(max_results=3)    # the best 3 pages
    found = tavily.invoke({"query": query})

    if len(found["results"]) == 0:
        return "The web search found nothing."

    # Join the 3 pages into one text
    all_pages = ""
    for page in found["results"]:
        title = page["title"]
        text = page["content"][:400]
        link = page["url"]
        all_pages = all_pages + f"{title}\n{text}\nLink: {link}\n\n"

    return all_pages


# ---------- Try both tools ----------
if __name__ == "__main__":
    paper = search_arxiv.invoke("1706.03762")
    print(f"PAPER: {paper}")
    print("-" * 60)

    news = search_web.invoke("latest news about ISRO")
    print(f"WEB: {news}")
