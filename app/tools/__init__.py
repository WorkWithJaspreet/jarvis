from .files import list_files, read_file, write_file
from .shell import run_shell
from .web import web_search
from .browser import browse_page, screenshot_page
from .memory_tools import remember, recall
from .schedule import schedule_task, cancel_task, list_tasks
from ..subagents import delegate_research, delegate_file_review


READ_ONLY_TOOLS = [list_files, read_file, web_search, browse_page, recall]


MAIN_TOOLS = READ_ONLY_TOOLS + [write_file, run_shell, screenshot_page, remember,
                                schedule_task, cancel_task, list_tasks,
                                delegate_research, delegate_file_review]
