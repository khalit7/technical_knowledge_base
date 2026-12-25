"""An edit that waits for a yes (Advanced, A3): asks.py with edit_file in ASK_FIRST. Three cases: killed just after the approved edit; a colleague changes the file before the yes; nothing special. usage: python3 -B approve.py   writes approve.json. A script stands in for the model."""
import hashlib, json, os, pathlib, shutil, signal, subprocess, sys, tempfile
HERE = pathlib.Path(__file__).resolve().parent; sys.path[:0] = [str(HERE), str(HERE.parents[2] / "src/world")]; import finch, sandbox
START = pathlib.Path.home() / "kb_data/agents/world/tasks/closing-time/start"; SAYS = json.loads((HERE / "script.json").read_text())["replies"]
def child(box, kill):
    os.chdir(box); project = pathlib.Path(box) / "work"; import asks, keyed
    def act(name, args, key=None):
        out = finch.act(name, args, project, finch.Settings())["result"]; open("log", "a").write(name + "\n")
        if name == kill: os.kill(os.getpid(), signal.SIGKILL)
        return out
    def model(messages): n = sum(m["role"] == "assistant" for m in messages); return SAYS[n] if n < 2 else "stop here"
    keyed.find_calls = finch.find_calls; asks.ASK_FIRST = {"edit_file"}; asks.act, asks.ask_model = act, model
    asks.first_messages = lambda task: [{"role": "system", "content": "s"}, {"role": "user", "content": task}]
    asks.fingerprint = lambda: hashlib.sha256(b"".join(p.read_bytes() for p in sorted(project.rglob("*")) if p.is_file())).hexdigest()[:12]
    print(asks.work("task"))
def case(name):
    box = pathlib.Path(tempfile.mkdtemp(prefix="l14_")); sandbox.copy_project(START, box); f = box / "work/kiosk/hours.py"
    def go(kill="-", code=0): p = subprocess.run([sys.executable, "-B", __file__, str(box), kill], capture_output=True, text=True); assert p.returncode == code, p.stderr; return p.stdout.strip()
    asked = go(); next(box.glob("*.question")).with_suffix(".answer").write_text("yes")
    if name.startswith("colleague"): f.write_text(f.read_text() + "# note\n")
    if name.startswith("killed"): go("edit_file", -9)
    go(); m = json.loads((box / "closing-time.json").read_text())
    r = {"asked": asked[:40], "result in the list": [x["content"] for x in m if x["role"] == "tool"][1], "edits carried out": (box / "log").read_text().count("edit_file"), "file repaired": "when.time() < closes" in f.read_text()}; shutil.rmtree(box); return r
if __name__ == "__main__":
    if len(sys.argv) > 2: child(*sys.argv[1:]); sys.exit()
    out = {n: case(n) for n in ("killed after the approved edit", "colleague changes the file", "nothing special")}
    (HERE / "approve.json").write_text(json.dumps(out, indent=1) + "\n"); print(json.dumps(out, indent=1))
