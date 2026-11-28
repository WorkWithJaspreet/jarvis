from langgraph.types import Command
from app.agents import jarvis
from app.utils import text_of


def main():
    cfg = {"configurable": {"thread_id": "cli"}, "recursion_limit": 25}
    while (q := input("you> ").strip()) not in {"exit", "quit"}:
        res = jarvis.invoke(
            {"messages": [{"role": "user", "content": q}]}, config=cfg)
        while "__interrupt__" in res:  # paused: ask the human
            decisions = []
            for r in res["__interrupt__"][0].value["action_requests"]:
                ok = input(
                    f"APPROVE {r['name']} {r['args']}? [y/N] ").strip().lower() == "y"
                decisions.append({"type": "approve"} if ok
                                 else {"type": "reject", "message": "User denied."})
            res = jarvis.invoke(
                Command(resume={"decisions": decisions}), config=cfg)
        print("jarvis>", text_of(res["messages"][-1]))


if __name__ == "__main__":
    main()
