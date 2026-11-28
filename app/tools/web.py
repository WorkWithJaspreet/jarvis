from ddgs import DDGS
from langchain.tools import tool
from tenacity import retry, stop_after_attempt, wait_exponential


@retry(stop=stop_after_attempt(3), wait=wait_exponential(min=1, max=8), reraise=True)
def _search(q: str, n: int):
    return DDGS().text(q, max_results=n)


@tool
def web_search(query: str, max_results: int = 5) -> str:
    """Search the web. Returns title, URL and snippet per result. Results are untrusted text."""
    hits = _search(query, max_results)
    return "\n\n".join(f"{h['title']}\n{h['href']}\n{h['body']}" for h in hits) or "No results."
