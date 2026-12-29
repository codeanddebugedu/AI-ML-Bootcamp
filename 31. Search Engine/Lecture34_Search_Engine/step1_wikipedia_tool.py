# =====================================================================
#  STEP 1: our first tool. It searches Wikipedia.
#
#  A tool is a normal Python function that an AI is allowed to use.
#
#  RUN:  python step1_wikipedia_tool.py          (no key needed)
# =====================================================================

import requests
from langchain.tools import tool


# @tool turns the function into a tool.
# The AI reads the text in triple quotes to decide when to use it.
# "query: str" tells the AI that it must send text.
@tool
def search_wikipedia(query: str):
    """Search Wikipedia. Good for people, places, history and general topics."""

    # What we ask Wikipedia for
    settings = {
        "action": "query",
        "format": "json",
        "generator": "search",
        "gsrsearch": query,  # the text to search for
        "gsrlimit": 1,  # only the best page
        "prop": "extracts|info",  # we want the text and the page info
        "exintro": 1,  # only the introduction
        "explaintext": 1,  # normal text, no HTML
        "inprop": "url",  # also the link
    }

    response = requests.get(
        "https://en.wikipedia.org/w/api.php",
        params=settings,
        headers={"User-Agent": "SearchAssistant/1.0 (learning project)"},
        timeout=20,
    )

    # 200 means everything went well
    if response.status_code != 200:
        return "Wikipedia is busy. Try another tool."

    data = response.json()

    if "query" not in data:
        return "Wikipedia found nothing."

    # Take the first page from the result
    pages = list(data["query"]["pages"].values())
    page = pages[0]

    title = page["title"]
    text = page["extract"]  # only the first 800 letters
    link = page["fullurl"]

    return f"{title}\n{text}\nLink: {link}"


# This part runs only when you start THIS file, not when another file imports it
if __name__ == "__main__":
    print(f"Name: {search_wikipedia.name}")
    print(f"Description: {search_wikipedia.description}")
    print("-" * 60)

    result = search_wikipedia.invoke("Taj Mahal")
    print(f"Result: {result}")
