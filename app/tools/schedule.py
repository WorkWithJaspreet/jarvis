from apscheduler.triggers.cron import CronTrigger
from langchain.tools import tool
from ..config import settings
from ..scheduler import scheduler, run_scheduled_task


@tool
def schedule_task(job_id: str, cron: str, prompt: str) -> str:
    """Schedule a recurring READ-ONLY task. cron is a 5-field crontab string, e.g. '0 8 * * *' = daily 08:00.
    The result is appended to workspace/reports/<job_id>.md."""
    scheduler.add_job(run_scheduled_task, CronTrigger.from_crontab(cron, timezone=settings.timezone),
                      args=[job_id, prompt], id=job_id, replace_existing=True)
    return f"Scheduled '{job_id}' with cron '{cron}'."


@tool
def cancel_task(job_id: str) -> str:
    """Cancel a scheduled task by id."""
    scheduler.remove_job(job_id)
    return f"Cancelled '{job_id}'."


@tool
def list_tasks() -> str:
    """List scheduled tasks and their next run time."""
    jobs = scheduler.get_jobs()
    return "\n".join(f"{j.id}: next {j.next_run_time}" for j in jobs) or "No scheduled tasks."
