"""How big is the saved state? The 60 steps of lesson 13's run (april-journal_2) are put, message by message, into our file and into LangGraph's SQLite checkpointer (graph of one node). usage: python -B sizes.py   writes sizes.json. No model, no tool."""
import json, operator, pathlib, sqlite3, tempfile, os
from typing import Annotated, TypedDict
from langgraph.graph import StateGraph, START, END
from langgraph.checkpoint.sqlite import SqliteSaver
R = pathlib.Path.home() / "kb_data/agents/world/records/loop_small/april-journal_2.jsonl"; ev = [json.loads(l) for l in open(R)]
first = ev[0]["messages"]; rest = [{"role": "assistant", "content": e["text"]} if e["kind"] == "model" else {"role": "tool", "content": e["result"]} for e in ev if e["kind"] in ("model", "tool")]
ours = [len(json.dumps(first + rest[:n])) for n in range(len(rest) + 1)]
class State(TypedDict): messages: Annotated[list, operator.add]
db = pathlib.Path(tempfile.mkdtemp()) / "runs.db"; con = sqlite3.connect(db, check_same_thread=False); total = []
def size(): return con.execute("select coalesce(sum(length(checkpoint)+length(metadata)),0) from checkpoints").fetchone()[0] + con.execute("select coalesce(sum(length(value)),0) from writes").fetchone()[0]
def step(s): n = len(s["messages"]) - len(first); total.append(size()); return {"messages": [rest[n]]}
g = StateGraph(State); g.add_node(step); g.add_edge(START, "step"); g.add_conditional_edges("step", lambda s: "step" if len(s["messages"]) < len(first) + len(rest) else END); app = g.compile(checkpointer=SqliteSaver(con))
app.invoke({"messages": first}, {"configurable": {"thread_id": "1"}}, durability="sync"); total.append(size())
out = {"messages": len(rest), "our file, bytes after each message": ours, "LangGraph, bytes in the database after each message": total, "checkpoints": con.execute("select count(*) from checkpoints").fetchone()[0], "file on the disk": os.path.getsize(db)}
pathlib.Path(__file__).with_name("sizes.json").write_text(json.dumps(out) + "\n"); print(len(rest), ours[-1], total[-1], out["checkpoints"], out["file on the disk"], ours[:8], total[:8])
