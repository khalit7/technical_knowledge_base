"""Scores every kept state of the project, in the sandbox. usage: python3 -B score.py     Writes scores.json {task: {hash: {passed, own}}}.
passed: the hidden test and the 46 old tests (the world's rule); own: python3 -m unittest on the state as it is, with whatever tests stand in it. No model."""
import json, pathlib, shutil, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
W = pathlib.Path.home() / "tech_knowledge_base/technical_knowledge_base/agents_and_retrieval/topic_agentic_harnesses/src/world"; sys.path.insert(0, str(W))
import build_tasks as B, sandbox as S
HERE = pathlib.Path(__file__).resolve().parent; F = HERE / "scores.json"; D = json.loads(F.read_text()) if F.exists() else {}
def go(p):
    t, h = p.parent.name, p.name
    if h in D.get(t, {}): return
    tmp = pathlib.Path(tempfile.mkdtemp(prefix="finch_")); w = S.copy_project(p / "work", tmp)
    try: r = B.hidden(w, t); own = B.unit(w); D.setdefault(t, {})[h] = {"passed": r["passed"], "own": own["code"] == 0, "own_stopped": own["stopped"]}
    finally: shutil.rmtree(tmp)
ps = sorted(p for p in (HERE / "snaps").glob("*/*"))
with ThreadPoolExecutor(4) as ex: list(ex.map(go, ps))
F.write_text(json.dumps(D)); print("states scored:", sum(len(v) for v in D.values()), "of", len(ps))
