import operator
from typing import Annotated, TypedDict
from langgraph.graph import StateGraph, START, END
from langgraph.types import RetryPolicy
from pydantic import BaseModel, Field
from .llm import get_model
from .subagents import unattended
from .utils import text_of


class Plan(BaseModel):
    steps: list[str] = Field(
        description="3 to 6 short, concrete, ordered steps")


class State(TypedDict):
    goal: str
    plan: list[str]
    idx: int
    results: Annotated[list[str], operator.add]  # reducer: each node appends
    answer: str


model = get_model()


def planner(s: State):
    plan = model.with_structured_output(Plan).invoke(
        f"Break this goal into the fewest steps (web research and file reading only):\n{s['goal']}")
    return {"plan": plan.steps, "idx": 0}


def executor(s: State):
    step = s["plan"][s["idx"]]
    done = "\n".join(f"- {r}" for r in s["results"]) or "(nothing yet)"
    out = unattended.invoke({"messages": [{"role": "user",
                                           "content": f"Goal: {s['goal']}\nSo far:\n{done}\n\nDo ONLY this step:\n{step}"}]},
                            config={"recursion_limit": 15})
    return {"results": [f"{step}: {text_of(out['messages'][-1])}"], "idx": s["idx"] + 1}


def more_steps(s: State):
    return "executor" if s["idx"] < len(s["plan"]) else "finish"


def finish(s: State):
    summary = model.invoke("Write the final answer for the user from these step results.\nGoal: "
                           + s["goal"] + "\n\n" + "\n".join(s["results"]))
    return {"answer": text_of(summary)}


g = StateGraph(State)
g.add_node("planner", planner, retry_policy=RetryPolicy(max_attempts=3))
g.add_node("executor", executor,
           retry_policy=RetryPolicy(max_attempts=3, initial_interval=1.0, backoff_factor=2.0))
g.add_node("finish", finish)
g.add_edge(START, "planner")
g.add_edge("planner", "executor")
g.add_conditional_edges("executor", more_steps, {
                        "executor": "executor", "finish": "finish"})
g.add_edge("finish", END)
plan_app = g.compile()


def plan_and_run(goal: str) -> dict:
    return plan_app.invoke({"goal": goal, "results": []})
