from datetime import datetime
from apscheduler.jobstores.sqlalchemy import SQLAlchemyJobStore
from apscheduler.schedulers.background import BackgroundScheduler
from .config import settings
from .utils import text_of


scheduler = BackgroundScheduler(
    jobstores={"default": SQLAlchemyJobStore(
        url=f"sqlite:///{settings.data_dir}/jobs.db")},
    timezone=settings.timezone)


# must be a module-level function to be persisted
def run_scheduled_task(job_id: str, prompt: str):
    from .subagents import unattended
    out = unattended.invoke({"messages": [{"role": "user", "content": prompt}]},
                            config={"recursion_limit": 20})
    reports = settings.workspace / "reports"
    reports.mkdir(exist_ok=True)
    with (reports / f"{job_id}.md").open("a", encoding="utf-8") as f:
        f.write(
            f"\n\n## {datetime.now():%Y-%m-%d %H:%M}\n{text_of(out['messages'][-1])}\n")
