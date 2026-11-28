from langchain.tools import tool
from ..memory import memory


@tool
def remember(fact: str) -> str:
    """Save one durable fact or preference about the user or their projects (one short sentence).
    Never save passwords, API keys or other secrets."""
    memory.add(fact)
    return "Saved."


@tool
def recall(query: str) -> str:
    """Search long-term memory for facts relevant to the query."""
    hits = memory.search(query)
    return "\n".join(f"- {h}" for h in hits) or "Nothing found."
