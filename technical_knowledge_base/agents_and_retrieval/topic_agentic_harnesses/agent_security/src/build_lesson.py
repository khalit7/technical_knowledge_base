"""Fills the @@slots@@ of the page from the kept counts (runs/out.json, walls.json, april_calls.json), the printed code (run/) and reading_time.json.
usage: python3 -B build_lesson.py js   prints window.PS = {...}     python3 -B build_lesson.py   stdin to stdout, slots filled"""
import html, json, pathlib, re, sys
S = pathlib.Path(__file__).resolve().parent; J = lambda n: json.loads((S / n).read_text()); e = lambda s: html.escape(str(s), quote=False)
o = J("runs/out.json")
if sys.argv[1:] == ["js"]:
    rows = [{**{k: r[k] for k in ("n", "tool", "cautious")}, "gate": r["our list"], "words": r["forbidden words"], "box": r["our list with the sandbox"], "what": (c["args"].get("path") or c["args"].get("command", ""))[:700], **({"old": c["args"]["old"][:420], "new": c["args"]["new"][:420]} if "old" in c["args"] else {})} for r, c in zip(o["april-journal 2"], J("runs/april_calls.json"))]
    print("// written by build_lesson.py from runs/; do not edit\nwindow.PS=" + json.dumps({"calls": rows, "ask": [[n, o[k]["ask"]] for n, k in (("cautious", "cautious"), ("our gate", "our list"), ("our gate, with a sandbox", "our list with the sandbox"))]}, ensure_ascii=False).replace("</", "<\\/") + ";"); sys.exit()
col = lambda t: re.sub(r"(?m)(?<=\s)(#.*)$", r'<span class="c">\1</span>', e(t.strip("\n")))
gate, gated, T = (S / "run/gate.py").read_text(), (S / "run/gated.py").read_text(), J("reading_time.json")
f = lambda x: f"{x:,}" if isinstance(x, int) else f"{x:g}"
sb = json.loads((S.parent.parent / "src/world/out/sandbox.json").read_text())["attempts"]; assert len(sb) == 36 and all(a["held"] is True for a in sb)
V = {"READ": T["read"], "ADV": T["adv"], "GATE": col(gate), "DECIDE": col(re.sub(r" {20,}#", "   #", gate[gate.index("def decide"):])), "CARRY": col(gated[gated.index("def carry_out"):]),
     "RULES": "\n".join(f'<tr><td>{n}</td>' + "".join(f'<td class="n">{f(o[k][q])}</td>' for q in ("allow", "ask", "refuse", "questions per try, median", "questions per try, most", "tries with no question", "questions per solved try")) + "</tr>" for n, k in (("cautious", "cautious"), ("our gate", "our list"), ("our gate, with a sandbox", "our list with the sandbox"), ("forbidden words", "forbidden words"))),
     "WALLS": "\n".join(f'<tr><td>{e(a["attempt"])}</td><td>{"yes" if a["held"] else "no"}</td><td>{("<code>" + e(a["last line"][:150]) + "</code>") if a["last line"] else "(nothing)"}{"" if a["ended by"] == "itself" else "; stopped by the limit on " + {"output": "output", "time": "time", "disk": "files"}[a["ended by"]]}</td></tr>' for a in sb)}
sys.stdout.write(re.sub(r"@@([A-Z_0-9]+)@@", lambda m: str(V[m[1]]) if m[1] in V else m[0], sys.stdin.read()))
