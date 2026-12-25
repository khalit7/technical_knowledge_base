"""Two measurements for section 7. (1) "async", the second start looks at the file first: how often has the shop two messages when the kill comes 0, 5 or 20 milliseconds after the shop has the message? (2) What waiting for the disk costs: the graph's 9 rounds with replies and actions that take no time, "sync" against "exit" (which writes once), each run with a new database file.
usage: ~/kb_data/agents/l14/venv/bin/python -B delay.py   writes delay.json. No model."""
import json, os, pathlib, statistics as st, subprocess, sys, tempfile, time
HERE = pathlib.Path(__file__).resolve().parent
ROUNDS = r'''
import json, sys, time
import keyed, graph
says = ["CALL"] * 4 + ["end"]
keyed.find_calls = lambda text: [("send_message", {"text": "x"})] if text == "CALL" else []
graph.ask_model = lambda m: says[sum(x["role"] == "assistant" for x in m)]
graph.act = lambda *a: "ok"
graph.first_messages = lambda task: [{"role": "system", "content": "x" * 1500}, {"role": "user", "content": task}]
t = time.perf_counter(); graph.work("task", durability=sys.argv[1]); print(time.perf_counter() - t)
'''
def rounds(d):
    with tempfile.TemporaryDirectory(dir=pathlib.Path.home() / "kb_data/agents/l14") as box: return float(subprocess.run([sys.executable, "-B", "-c", ROUNDS, d], cwd=box, env={**os.environ, "PYTHONPATH": str(HERE)}, capture_output=True, text=True, check=True).stdout)
if __name__ == "__main__":
    from again import G, count, many
    out = {"two messages": {}}
    for ms, n in ((0, 100), (5, 60), (20, 60)):
        os.environ["ACTION_SECONDS"] = str(ms / 1000); r = count(many(n, "graph", "4:act", .5, "looks first", {"durability": "async"}))
        out["two messages"][f"{ms} ms"] = {"tries": n, "two": r["messages at the shop"].get(2, 0)}; print(ms, r, flush=True)
    t = {d: [] for d in ("sync", "async", "exit")}
    for _ in range(30):
        for d in t: t[d].append(1000 * rounds(d))
    out["9 rounds, milliseconds, median of 30"] = {d: round(st.median(v), 1) for d, v in t.items()}; print(out["9 rounds, milliseconds, median of 30"])
    (HERE / "delay.json").write_text(json.dumps(out, indent=1) + "\n")
