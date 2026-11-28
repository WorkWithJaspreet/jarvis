import logging
import secrets
import threading
from collections import defaultdict
from contextlib import asynccontextmanager
from fastapi import Depends, FastAPI, Header, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from langgraph.errors import GraphRecursionError
from langgraph.types import Command
from pydantic import BaseModel
from .agents import jarvis
from .config import settings
from .planner import plan_and_run
from .scheduler import scheduler
from .utils import text_of


audit = logging.getLogger("jarvis.audit")
audit.setLevel(logging.INFO)
audit.addHandler(logging.FileHandler(settings.data_dir / "audit.log"))


@asynccontextmanager
async def lifespan(app: FastAPI):
    scheduler.start()
    yield
    scheduler.shutdown()

app = FastAPI(title="Jarvis", lifespan=lifespan)
app.add_middleware(CORSMiddleware, allow_origins=settings.allowed_origins,
                   allow_methods=["*"], allow_headers=["*"])


locks = defaultdict(threading.Lock)  # one message at a time per thread_id


def auth(x_api_key: str = Header(...)):
    if not secrets.compare_digest(x_api_key, settings.jarvis_api_key):
        raise HTTPException(401, "Invalid API key")


class ChatIn(BaseModel):
    message: str
    thread_id: str = "default"


class ApproveIn(BaseModel):
    thread_id: str = "default"
    approve: bool
    reason: str = "Rejected by user."


class PlanIn(BaseModel):
    goal: str


def cfg(tid: str):
    return {"configurable": {"thread_id": tid}, "recursion_limit": settings.recursion_limit}


def respond(res: dict):
    if "__interrupt__" in res:
        return {"status": "needs_approval", "actions": res["__interrupt__"][0].value["action_requests"]}
    return {"status": "done", "reply": text_of(res["messages"][-1])}


@app.get("/health")
def health():
    return {"ok": True}


@app.post("/chat", dependencies=[Depends(auth)])
def chat(body: ChatIn):
    with locks[body.thread_id]:
        try:
            inp = {"messages": [{"role": "user", "content": body.message}]}
            res = jarvis.invoke(inp, config=cfg(body.thread_id))
        except GraphRecursionError:
            raise HTTPException(
                422, "Agent hit its step limit. Try a smaller task.")
    return respond(res)


@app.post("/approve", dependencies=[Depends(auth)])
def approve(body: ApproveIn):
    with locks[body.thread_id]:
        pending = [i for t in jarvis.get_state(
            cfg(body.thread_id)).tasks for i in t.interrupts]
        if not pending:
            raise HTTPException(409, "Nothing is waiting for approval.")
        n = len(pending[0].value["action_requests"])
        d = {"type": "approve"} if body.approve else {
            "type": "reject", "message": body.reason}
        res = jarvis.invoke(
            Command(resume={"decisions": [d] * n}), config=cfg(body.thread_id))
    return respond(res)


@app.post("/plan", dependencies=[Depends(auth)])
def plan(body: PlanIn):
    out = plan_and_run(body.goal)
    return {"plan": out["plan"], "answer": out["answer"]}


@app.get("/history/{thread_id}", dependencies=[Depends(auth)])
def history(thread_id: str):
    msgs = jarvis.get_state(cfg(thread_id)).values.get("messages", [])
    return [{"role": m.type, "text": text_of(m)} for m in msgs if m.type in ("human", "ai") and text_of(m)]
