from langchain.tools import tool
import requests
from bs4 import BeautifulSoup
from tavily import TavilyClient
import os
from dotenv import load_dotenv
from rich import print 

load_dotenv()

tavily = TavilyClient(api_key=os.getenv("TAVILY_API_KEY"))

    
@tool
def web_search(query: str) -> str:
    """ search the web for recent and reliable information on a topic . Return titles , URLs and snippets. """
    results = tavily.search(
    query=query,
    max_results=5
)
    
    out = [] 

    for r in results['results']:
     out.append(
        f"Title: {r['title']}\n"
        f"URL: {r['url']}\n"
        f"Snippet: {r['content'][:300]}\n"
    )
    return "\n".join(out)

# print(web_search.invoke("What are the recent news about war?"))

@tool
def scrape_website(url: str) -> str:
    """Scrape and return clean text content from a given URL for deeper reading."""

    try:
        resp = requests.get(url, timeout=8)

        soup = BeautifulSoup(resp.text, "html.parser")

        for tag in soup(["script", "style", "nav", "footer"]):
            tag.decompose()

        return soup.get_text(separator=" ", strip=True)[:3000]

    except Exception as e:
        return f"Could not scrape URL: {str(e)}"

# print(scrape_website.invoke("https://www.bbc.com/business"))