"""One node that asks a person, written in three ways. usage: python3 -B pause.py   writes pause.json. No model."""
import json, operator, pathlib, tempfile, os
from typing import Annotated, TypedDict
from langgraph.graph import StateGraph, START, END
from langgraph.checkpoint.memory import InMemorySaver
from langgraph.types import Command, interrupt
HERE = pathlib.Path(__file__).resolve().parent; sent = []
def send_message(to, text): sent.append([to, text])
class State(TypedDict):
    text: str
    answer: str
# shown
def tell_the_shop(state):
    send_message("the owner", "Please look: may I tell the shop?")
    answer = interrupt("May I tell the shop?")
    if answer == "yes":
        send_message("the shop", state["text"])
    return {"answer": answer}
# end
def notify(state): send_message("the owner", "Please look: may I tell the shop?")
def ask(state):
    answer = interrupt("May I tell the shop?")
    if answer == "yes": send_message("the shop", state["text"])
    return {"answer": answer}
def run(nodes):
    sent.clear(); g = StateGraph(State); last = START
    for n in nodes: g.add_node(n); g.add_edge(last, n.__name__); last = n.__name__
    g.add_edge(last, END); app = g.compile(checkpointer=InMemorySaver()); c = {"configurable": {"thread_id": "1"}}
    first = app.invoke({"text": "Repaired."}, c); before = list(sent); app.invoke(Command(resume="yes"), c)
    count = lambda L: {w: sum(t == w for t, _ in L) for w in ("the owner", "the shop")}
    return {"question": first["__interrupt__"][0].value, "sent before the answer": count(before), "sent in all": count(sent)}
if __name__ == "__main__":
    out = {"in one node": run([tell_the_shop]), "in a node of its own": run([notify, ask])}
    assert out["in one node"]["sent in all"] == {"the owner": 2, "the shop": 1} and out["in a node of its own"]["sent in all"] == {"the owner": 1, "the shop": 1}, out
    (HERE / "pause.json").write_text(json.dumps(out, indent=1) + "\n"); print(json.dumps(out, indent=1))
