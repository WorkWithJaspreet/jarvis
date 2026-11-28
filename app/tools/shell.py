from langchain.tools import tool
from ..security import run_command


@tool
def run_shell(command: str) -> str:
    """Run a read-only shell command (ls, cat, head, tail, wc, grep, pwd, date, echo, sort, uniq) inside the workspace."""
    return run_command(command)
