def text_of(msg) -> str:
    """Plain text of a LangChain message (content can be a str or a list of blocks)."""
    c = msg.content

    if isinstance(c, str):
        return c

    return "".join(b.get("text", "") for b in c if isinstance(b, dict) and b.get("type") == "text")


def last_human_text(messages) -> str:
    for m in reversed(messages):
        if m.type == "human":
            return text_of(m)

    return ""
