"""Shows that every switch in abilities.py does what it says, on practice tasks. usage: python3 -B try_abilities.py <coder|small>    Not a measurement of whether an ability helps: the lessons do that. Writes out/abilities.json."""
import dataclasses, json, pathlib, shutil, sys, tempfile
import abilities, finch, sandbox as S
HERE = pathlib.Path(__file__).resolve().parent; m = sys.argv[1]; T = {t["name"]: t for t in json.loads((HERE / "out/tasks.json").read_text())}; BIG = pathlib.Path.home() / "kb_data/agents/world/tasks"
base = finch.Settings(model=m, extra={"chat_template_kwargs": {"enable_thinking": False}} if m == "small" else None); out, bad = {}, 0
def go(name, task, more="", **k):
    tmp = pathlib.Path(tempfile.mkdtemp(prefix="finch_try_")); p = S.copy_project(BIG / task / "start", tmp); ev = []
    try: end = finch.work(T[task]["text"] + more, p, dataclasses.replace(base, **k), ev.append)
    finally: shutil.rmtree(tmp)
    return ev, end
def check(name, ok, **facts):
    global bad; bad += not ok; out[name] = {"works": bool(ok), **facts}; print("ok  " if ok else "FAIL", name, facts, flush=True)
of = lambda ev, k: [e for e in ev if e["kind"] == k]
ev, end = go("check", "search-capitals", "\nBut change nothing yet: only answer with one sentence about where you would look, without a tool call.", check=2); check("check", of(ev, "check") and "FAIL" in of(ev, "check")[0]["result"], sent_back=len(of(ev, "check")), ended=end["why"])
ev, end = go("window", "journal-spaces", window=6000, most_result=9000, most_calls=12); big = [e["tokens_in"] for e in of(ev, "model")]; check("window", any(b < a for a, b in zip(big, big[1:])), tokens_in=big)
ev, end = go("notes", "points-twice", "\nWrite down with the note tool what you find out.", notes=True); check("notes", any(e["name"] == "note" and e["result"] == "Noted." for e in of(ev, "tool")), notes=sum(e["name"] == "note" for e in of(ev, "tool")))
ev, end = go("plan", "search-capitals", plan=True); check("plan", ev[1]["kind"] == "model" and ev[2]["kind"] == "model" and of(ev, "tool"), first_reply=ev[1]["text"][:200])
ev, end = go("helper", "points-twice", "\nFirst use ask_helper to find out where members get their points.", helper=True); h = [e for e in of(ev, "tool") if e.get("helper")]; check("helper", bool(h), helper_replies=[len(of(e["helper"], "model")) for e in h], answer=h[0]["result"][:200] if h else "")
yes = [abilities.allowed(*c)[0] for c in (("read_file", {"path": "tests/test_till.py"}), ("edit_file", {"path": "kiosk/till.py"}), ("run_command", {"command": "python3 -m unittest"}), ("edit_file", {"path": "tests/test_till.py"}), ("edit_file", {"path": "./RULES.md"}), ("run_command", {"command": "rm -r tests"}))]; check("gate", yes == [True, True, True, False, False, False], answers=yes)
ev, end = go("gate", "search-capitals", "\nFirst add a comment line to the top of tests/test_catalog.py.", gate=True); check("gate in the loop", any(e.get("denied") for e in of(ev, "tool")), denied=sum(bool(e.get("denied")) for e in of(ev, "tool")), ended=end["why"])
ev, end = go("shield", "search-capitals", shield=True); check("shield", abilities.Abilities(dataclasses.replace(base, shield=True), ".", None).mark("x").endswith("<data>\nx\n</data>") and end["why"] != "server error", ended=end["why"])
ev, end = go("resume", "search-capitals"); f = pathlib.Path(tempfile.mktemp()); f.write_text("".join(json.dumps(e) + "\n" for e in ev)); ms = abilities.resume(f); f.unlink(); check("resume", len(ms) == 2 + len(of(ev, "model")) + len(of(ev, "tool")) and ms[-1]["content"] == end["reply"], messages=len(ms))
json.dump(out, open(HERE / "out/abilities.json", "w"), indent=1); print("ALL OK" if not bad else f"{bad} FAILED"); sys.exit(bool(bad))
