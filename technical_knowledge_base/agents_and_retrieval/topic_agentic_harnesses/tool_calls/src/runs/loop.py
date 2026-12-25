"""finch's plain loop, unchanged world code, own records. usage: python3 -B loop.py [first run] [runs]   Writes records/loop/<task>_<run>.jsonl"""
import dataclasses, json, pathlib, shutil, sys, tempfile, time
from concurrent.futures import ThreadPoolExecutor
W = pathlib.Path.home() / "tech_knowledge_base/technical_knowledge_base/agents_and_retrieval/topic_agentic_harnesses/src/world"; sys.path.insert(0, str(W))
import finch, sandbox as S
BIG = pathlib.Path.home() / "kb_data/agents/world"; OUT = pathlib.Path(__file__).resolve().parent / "records/loop"; OUT.mkdir(parents=True, exist_ok=True)
s = finch.Settings(model="small", server="http://127.0.0.1:8018/v1", extra={"chat_template_kwargs": {"enable_thinking": False}})
tasks = [t for t in json.loads((W / "out/tasks.json").read_text()) if t["set"] == "test"]; a, n = int((sys.argv + ["6"])[1]), int((sys.argv + ["6", "5"])[2]) if len(sys.argv) > 2 else 5
def one(j):
    t, r = j; p = OUT / f"{t['name']}_{r}.jsonl"
    if p.exists(): return
    tmp = pathlib.Path(tempfile.mkdtemp(prefix="finch_")); ev = []
    try:
        end = finch.work(t["text"], S.copy_project(BIG / "tasks" / t["name"] / "start", tmp), dataclasses.replace(s, seed=r), ev.append)
        if end["why"] == "server error": raise RuntimeError(end["reply"])
        p.write_text("".join(json.dumps(e) + "\n" for e in ev))
    finally: shutil.rmtree(tmp, ignore_errors=True)
start = time.time()
with ThreadPoolExecutor(16) as ex: list(ex.map(one, [(t, r) for r in range(a, a + n) for t in tasks]))
print("loop records", len(list(OUT.glob("*.jsonl"))), f"{time.time() - start:.0f} s")
