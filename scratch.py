
from app.agents import jarvis
from app.utils import text_of

result = jarvis.invoke(
    {
        "messages": [
            {
                "role": "user",
                "content": "Create notes/a.md with a haiku"
            }
        ]
    },
    config={
        "configurable": {
            "thread_id": "test-session-001"
        }
    }
)

for message in result["messages"]:
    print("\nTYPE:", message.type)
    print("CONTENT:", text_of(message))
    print("TOOL CALLS:", getattr(message, "tool_calls", None))
