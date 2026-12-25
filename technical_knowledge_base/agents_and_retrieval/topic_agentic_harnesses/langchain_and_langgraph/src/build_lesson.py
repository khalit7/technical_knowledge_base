"""Fills the @@slots@@ of the page from the kept runs (run/*.json), the printed code (run/*.py) and reading_time.json.
usage: python3 -B build_lesson.py js   prints window.ST = {...}     python3 -B build_lesson.py   stdin to stdout, slots filled"""
import html, json, pathlib, re, sys
S = pathlib.Path(__file__).resolve().parent; J = lambda n: json.loads((S / n).read_text()); e = lambda s: html.escape(str(s), quote=False)
c, small, big, per = J("run/crash.json"), J("run/sizes_small.json"), J("run/sizes.json"), J("run/person.json"); ag, ed = J("run/again.json"), J("run/edit_again.json")
ACT = ("read_file", "edit_file", "run_command", "send_message")
if sys.argv[1:] == ["js"]:
    row = lambda r: [[r["done"][a] for a in ACT], r["done"]["reply"], r["messages sent"]]
    print("// written by build_lesson.py from run/crash.json; do not edit\nwindow.ST=" + json.dumps({"saved": {k: row(r) for k, r in c["by hand, saved after each step"].items()}, "keyed": {k: row(r) for k, r in c["by hand, with a key"].items()},
        "none": c["nothing saved, killed after step 3"]["log"] and [[p, s, d, x.startswith("Error")] for p, s, d, x in c["nothing saved, killed after step 3"]["log"]], "again": [[p, s, d, x.startswith("Error")] for p, s, d, x in c["saved, killed after step 3"]["log"]]}, separators=(",", ":")) + ";"); sys.exit()
def code(f, a=None, b=None):
    t = (S / "run" / f).read_text()
    if a: t = t[t.index(a) + len(a):]
    if b: t = t[:t.index(b)]
    return re.sub(r"(#[^\n]*)", r'<span class="c">\1</span>', e(t.strip("\n")))
err = next(x for p, s, d, x in c["nothing saved, killed after step 3"]["log"] if p == 2 and d == "edit_file"); assert err.startswith("Error: old was found 0 times")
asks = (S / "run/asks.py").read_text(); lines = asks[asks.index("            do = asked"):asks.index("        elif messages[-1]")]; import textwrap
B = {s: b for s, _, b in small["step, messages, bytes"]}; f = lambda n: f"{n:,}"; rt = J("reading_time.json")
slot = {"READ": rt["read"], "ADV": rt["adv"], "ERR": e(err), "ERRSHORT": e(err.split(",")[0].replace("Error: ", "") + " ..."), "SAVED": code("saved.py"), "KEYED": code("keyed.py"), "ASKED": code("asks.py", "# shown\n", "def work(task)"),
    "ASKLINES": re.sub(r"(#[^\n]*)", r'<span class="c">\1</span>', e(textwrap.dedent(lines).strip("\n"))), "GRAPH": code("graph.py", "# shown\n", "# end"), "GRAPH1": code("graph.py", "# 1. state and nodes\n", "# 2."), "GRAPH2": code("graph.py", "# 2. edges\n", "# 3."), "GRAPH3": code("graph.py", "check_same_thread=False)\n", "    return end["), "PAUSE": code("pause.py", "# shown\n", "# end"),
    "B3": f(B[3]), "B5": f(B[5]), "WAITB": f(per["yes"]["bytes of the state while waiting"]), "OURS": f(big["our file, bytes after each message"][-1]), "THEIRS": f(big["LangGraph, bytes in the database after each message"][-1]), "CKPTS": big["checkpoints"],
    "AS5": sum(d["send_message"] == 2 for d in c["async, 20 times"]["5:before reply"]), "AS2": sum(d["read_file"] == 2 for d in c["async, 20 times"]["2:before reply"]), "AS4": sum(d["run_command"] == 2 for d in c["async, 20 times"]["4:before reply"])}
K = (S / "run/keyed.py").read_text(); between = lambda a, z: K[K.index(a):K.index(z, K.index(a))]
hl = lambda t: re.sub(r"(#[^\n]*)", r'<span class="c">\1</span>', e(t.strip("\n")))
slot["OURS1"] = hl("messages.append({\"role\": \"assistant\", \"content\": ask_model(messages)})\n\n" + textwrap.dedent(between("            name, args = calls[0]", "        elif")))
slot["OURS2"] = hl('calls = open_calls(messages)\nif calls:\n    ...    # carry out the first one\nelif messages[-1]["role"] == "assistant":\n    ...    # finished\nelse:\n    ...    # ask the model')
slot["OURS3"] = hl(between("STATE = ", "\n\n") + "\n\n" + textwrap.dedent(between("    if STATE.exists", "    while")) + "while True:\n    ...\n    save(messages)")
x = ed["closing-time_2, killed after the edit"]; slot["HASH1"], slot["HASH2"] = x["saved"], x["at the second start"]
q = c["async, 20 times"]["5:before reply"]; slot["AS5T"], slot["AS5E"], slot["AS5R"] = (sum(d[a] == 2 for d in q) for a in ("run_command", "edit_file", "read_file"))
AN = {"read_file": "the reading", "edit_file": "the edit", "run_command": "the tests", "send_message": "the message"}; T = ag["table"]
def twice(r):
    d = [(a, r["done twice"].get(a, 0)) for a in ACT if r["done twice"].get(a, 0)]
    if not d: return "<b>nothing</b>"
    if len(d) == 4 and all(n == r["tries"] for _, n in d): return "all four actions"
    return ", ".join(AN[a] + ("" if n == r["tries"] else f" (in {n} of {r['tries']} tries)") for a, n in d)
WHY = {"4:act": ("in step 4, between doing and saving", ("The reply was saved, the result was not.", "The same gap.", "Nothing was written before the kill. The new start finds no saved run and begins at step 1.")),
    "5:before reply": ("at the start of step 5, before the model writes", ("The next round had waited for the saving.", "The result of step 4 was still being written.", "As above.")),
    "5:while the model writes": ("at the end of step 5's half second, just before the reply arrives", ("As above.", "By now the writing was finished.", "As above."))}
slot["DURTABLE"] = '<div class="tw"><table class="st-t"><thead><tr><th>killed ...</th>' + "".join(f"<th>done twice with {m}</th>" for m in ('"sync"', '"async"', '"exit"')) + "</tr></thead><tbody>\n" + "\n".join(f"<tr><td>{w}</td>" + "".join(f"<td>{twice(T[k][d])}. <span class=\"st-y\">{y}</span></td>" for d, y in zip(("sync", "async", "exit"), ys)) + "</tr>" for k, (w, ys) in WHY.items()) + "\n</tbody></table></div>"
L = ag["another reply"]["looks first"]; two = lambda n: L[n]["messages at the shop"].get("2", 0)
GAP = (("sync", '"sync", and our loop', "Reply 4 is on the disk: the same call, the same key."), ("async", '"async"', "Reply 4 is sometimes not on the disk yet."), ("exit", '"exit"', "Nothing is on the disk: the run begins at step 1, and the new reply 4 is another one."))
assert two("our loop") == two("sync") and L["our loop"]["tries"] == L["sync"]["tries"]
slot["GAPTABLE"] = '<div class="tw"><table class="st-t"><thead><tr><th>killed when the shop has the message</th><th>done twice</th><th class="n">two messages at the shop</th><th>why</th></tr></thead><tbody>\n' + "\n".join(f'<tr><td>{t}</td><td>{twice(T["4:act"][n])}</td><td class="n">{two(n)} of {L[n]["tries"]} tries</td><td>{y}</td></tr>' for n, t, y in GAP) + "\n</tbody></table></div>"
slot["ASY"] = two("async"); dl = J("run/delay.json"); D, R9 = dl["two messages"], dl["9 rounds, milliseconds, median of 30"]
A0, A5 = D["0 ms"], D["5 ms"]; assert A5["two"] == D["20 ms"]["two"] == 0
slot["DELAY"] = f'With "async", a second series of kills at once after sending gave two messages in {A0["two"]} of {A0["tries"]} tries. When the program lived 5 thousandths of a second longer, it was {A5["two"]} of {A5["tries"]}. So the harm is rare, and a short test may not show it.'
slot["COST"] = f'about {round((R9["sync"] - R9["exit"]) / 9)} thousandths of a second for saving each round on our computer.'

O = ag["another reply"]["other words"]; slot["WORDS"] = f'we saw it with "exit" in {O["exit"]["replies"].get("10", 0) + O["exit"]["replies"].get("9", 0)} of {O["exit"]["tries"]} tries, with "async" in {O["async"]["replies"].get("6", 0)} of {O["async"]["tries"]}'
def killtable():
    g = c["graph"]; out = []; often = lambda r: (", ".join(f"{a} 2" + ("" if n == r["tries"] else f" in {n}") for a, n in r["done twice"].items()) or "nothing") + "; " + " or ".join(sorted(r["replies"])) + " replies"
    for k in g["sync"]:
        s, w = k.split(":"); w = {"before reply": "before the model replies", "before act": "after the reply, before the action", "act": "between doing and saving"}[w]
        cell = lambda r: (", ".join(f"{a} {n}" for a, n in r["done"].items() if a != "reply" and n > 1) or "nothing") + f'; {r["done"]["reply"]} replies'
        out.append(f"<tr><td>step {s}, {w}</td>" + f"<td>{cell(g['sync'][k])}</td><td>{often(ag['A2 async'][k])}</td><td>{cell(g['exit'][k])}</td></tr>")
    return "\n".join(out)
slot["KILLS"] = killtable()
t = sys.stdin.read()
def fill(m):
    if m[1] not in slot: sys.exit(f"no slot {m[1]}")
    return str(slot[m[1]])
sys.stdout.write(re.sub(r"@@([A-Z0-9]+)@@", fill, t))
