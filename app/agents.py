# from datetime import datetime
# from langchain.agents import create_agent
# from langchain.tools import tool
# from .llm import get_model


# @tool
# def current_time() -> str:
#     """Return the current local date and time (ISO format)."""
#     return datetime.now().isoformat(timespec="seconds")


# jarvis = create_agent(
#     model=get_model(),
#     tools=[current_time],
#     system_prompt="You are Jarvis, a concise and careful personal assistant.",
# )

import sqlite3
from langchain.agents import create_agent
from langchain.agents.middleware import HumanInTheLoopMiddleware
from langgraph.checkpoint.sqlite import SqliteSaver
from .config import settings
from .llm import get_model
from .middleware import tool_guard, with_memory
from .tools import MAIN_TOOLS


checkpointer = SqliteSaver(sqlite3.connect(
    settings.data_dir / "checkpoints.db", check_same_thread=False))


NEEDS_APPROVAL = {"write_file": True, "run_shell": True,
                  "schedule_task": True, "cancel_task": True}


jarvis = create_agent(
    model=get_model(),
    tools=MAIN_TOOLS,
    middleware=[with_memory, tool_guard,
                HumanInTheLoopMiddleware(interrupt_on=NEEDS_APPROVAL)],
    checkpointer=checkpointer,
)
