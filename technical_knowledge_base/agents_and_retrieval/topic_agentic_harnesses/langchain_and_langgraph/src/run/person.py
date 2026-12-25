"""Waiting for a person: the program asks and ends; what happens the next day. usage: python -B person.py   writes person.json. A script stands in for the model; the person's answer is a file that this test writes."""
import json, pathlib, shutil, subprocess, sys, tempfile
HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE.parents[2] / "src/world")); import sandbox
START = pathlib.Path.home() / "kb_data/agents/world/tasks/closing-time/start"; OLD = (START / "kiosk/hours.py").read_text()
def day(answers, night=None):
    box = pathlib.Path(tempfile.mkdtemp(prefix="l14_")); sandbox.copy_project(START, box); out = []
    def go(): p = subprocess.run([sys.executable, "-B", str(HERE / "stand.py"), "asks", str(box), "-"], capture_output=True, text=True); out.append(p.stdout.strip() or p.stderr[-400:])
    go(); state = (box / "closing-time.json").stat().st_size; files = sorted(f.name for f in box.glob("closing-time*")); early = (box / "sent.jsonl").exists()
    if night: (box / "work/kiosk/hours.py").write_text(night)
    for a in answers:
        q = sorted(box.glob("*.question"), key=lambda f: int(f.stem.rsplit("-", 1)[1]))[-1]; q.with_suffix(".answer").write_text(a); go()
    log = [json.loads(l) for l in open(box / "log.jsonl")]; pids = list(dict.fromkeys(e["process"] for e in log)); m = json.loads((box / "closing-time.json").read_text())
    r = {"printed": out, "bytes of the state while waiting": state, "files while waiting": files, "sent before an answer": early, "messages sent": len(open(box / "sent.jsonl").readlines()) if (box / "sent.jsonl").exists() else 0,
         "log": [[pids.index(e["process"]) + 1, e["step"], e["did"]] for e in log], "last results": [x["content"][:120] for x in m if x["role"] == "tool"], "right file": "when.time() < closes" in (box / "work/kiosk/hours.py").read_text()}
    shutil.rmtree(box); return r
if __name__ == "__main__":
    out = {"yes": day(["yes"]), "no": day(["no, I will call them"]), "the file changed overnight": day(["yes", "yes"], night=OLD)}
    (HERE / "person.json").write_text(json.dumps(out, indent=1) + "\n"); print(json.dumps(out, indent=1))
