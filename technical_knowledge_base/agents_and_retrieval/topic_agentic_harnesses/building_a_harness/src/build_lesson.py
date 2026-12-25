"""Fills the @@slots@@ of the page from the kept runs (runs/*.json), the printed files (run/, the world's finch.py) and reading_time.json.
usage: python3 -B build_lesson.py js   prints window.LP = {...}     python3 -B build_lesson.py   stdin to stdout, slots filled"""
import html, json, pathlib, re, sys
S = pathlib.Path(__file__).resolve().parent; W = S.parents[1] / "src/world"; J = lambda n: json.loads((S / "runs" / n).read_text())
e = lambda s: html.escape(s, quote=False); out, ex = J("out_test.json"), J("examples.json"); n = lambda x: f"{x:,}"; pct = lambda a, b=230: str(int(100 * a / b + .5))
def rng(r): return f"{int(r[0] + (.5 if r[0] >= 0 else -.5))} to {int(r[1] + (.5 if r[1] >= 0 else -.5))}"
if sys.argv[1:] == ["js"]:
    L = ex["lap"]; K = {"system": "s", "user": "u", "assistant": "m", "tool": "r"}
    cuts = [[v["by_model_solved"], v["cut_solved"], v["by_model_wrong"], v["cut_wrong"], v["other_solved"], v["other"] - v["other_solved"], v["tokens_in"], v["calls"]] for v in (out["cuts"][str(c)] for c in range(1, 61))]
    assert all(sum(c[:6]) == 230 for c in cuts); tok = [[k.replace("-", " to "), *v] for k, v in J("out_extra.json")["tokens read by tries with about n calls"].items()]
    print("// written by build_lesson.py from runs/; do not edit\nwindow.LP=" + json.dumps({"lap": L, "cuts": cuts, "tok": tok}).replace("</", "<\\/") + ";"); sys.exit()
def say(cls, k, t): return f'<div class="lp-say{cls}"><span class="k">{e(k)}</span><pre>{e(t)}</pre></div>'
def code(f): return re.sub(r"(?m)(?<=\s)(#.*)$", r'<span class="c">\1</span>', e((S / "run" / f).read_text().rstrip("\n")))
TINT = lambda t: re.sub(r"(?m)(?<=  )(#.*)$", r'<span class="c">\1</span>', e(t))
def snip(*parts):
    """Exact lines of loop_2.py: (first line starts with, number of lines), one after the other; '...' where lines are left out."""
    L = (S / "run/loop_2.py").read_text().split("\n"); out = []; at = None
    for start, k in parts:
        i = next(i for i, x in enumerate(L) if x.strip().startswith(start) and i >= (at or 0))
        if at is not None and i != at: q = L[at - 1]; out.append((re.match(" *", q)[0] + "    " if q.split("#")[0].rstrip().endswith(":") else re.match(" *", L[i])[0]) + "...")
        out += L[i:i + k]; at = i + k
    d = min(len(x) - len(x.lstrip()) for x in out if x.strip()); return TINT("\n".join(x[d:] for x in out))
PARTS = (("The words for the finish; the window", "2", "import json"), ("The note on repeats; all files", "5", "AGAIN = "), ("The start: limits, messages, counters", "1", "def work("), ("The budgets", "6 and 8", "    try:"),
    ("Ask: no room left, or cut off", "2", "            try:"), ("The model's ending", "1 and 2", "            messages.append"), ("The limit on calls", "4", "                if made =="), ("Carry the call out, or say that it is a repeat", "1 and 5", "                call = "), ("The test", "7", "                if test and"), ("The person", "8", "    except KeyboardInterrupt"))
def program():
    """loop_2.py whole, cut into the parts above; together they are the file, line for line."""
    T = (S / "run/loop_2.py").read_text().rstrip("\n"); at = [T.index(("\n" if i else "") + x[2]) + bool(i) for i, x in enumerate(PARTS)] + [len(T)]; assert at == sorted(at) and "".join(T[a:b] for a, b in zip(at, at[1:])) == T
    return "".join(f'<p class="lp-pn"><b>{i}</b> {e(n)} <span>section {k}</span></p><pre class="lp-code lp-part">{TINT(T[a:b].rstrip())}</pre>'.replace("section 1 and", "sections 1 and").replace("section 6 and", "sections 6 and") for i, ((n, k, _), a, b) in enumerate(zip(PARTS, at, at[1:]), 1))
def func(name): t = (W / "finch.py").read_text(); i = t.index(f"def {name}("); j = re.search(r"\n\n\n", t[i:]); return t[i:i + j.start()] if j else t[i:]
def track(rows): return '<ol class="lp-tr">' + "".join(f'<li style="--k:var({k})"><span class="n">{a}</span><span>{b}</span></li>' for a, k, b in rows) + "</ol>"
T = json.loads((S / "reading_time.json").read_text()); V = {"READ": T["read"], "ADV": T["adv"], "PARTS": e("\n\n\n".join(func(x) for x in ("ask_model", "find_calls", "act"))), "LOOP1": code("loop_1.py"), "LOOP2": program(),
    "ADDCUT": snip(("used =", 1), ("if used >=", 4)), "ADDFIN": snip(("if not calls", 5), ("for name, args", 5)), "ADDLIM": snip(("for name, args", 1), ("if made ==", 3)),
    "ADDCIR": snip(("call = name", 11)), "ADDBUD": snip(("if tokens >", 4), ("tokens +=", 1)), "ADDTEST": snip(("if test and", 2)), "ADDPER": snip(("try:", 2), ("except KeyboardInterrupt", 2))}
V.update({k: "".join(say(*x) for x in v) for k, v in ex["cards"].items()}); V.update({k: track(v) for k, v in ex["tracks"].items()}); V.update({k: e(v) for k, v in ex["texts"].items()})
C = out["cuts"]; ON = ' class="on"'
V["CUTROWS"] = "".join(f'<tr{ON if c == 30 else str()}><td>{c}</td><td class="n">{C[str(c)]["solved"]} ({pct(C[str(c)]["solved"])}%)</td><td class="n">{C[str(c)]["tokens_in"] / 1e6:.1f}</td><td class="n">{C[str(c)]["cut_wrong"] + C[str(c)]["cut_solved"]}</td></tr>' for c in (5, 10, 20, 30, 60))
V["CUTFULL"] = "".join(f'<tr><td>{c}</td><td class="n">{v["solved"]}</td><td class="n">{rng(v["range"])}%</td><td class="n">{rng(v["less_than_60"]["range"]) if c < 60 else ""}</td><td class="n">{v["by_model_solved"]} / {v["by_model_wrong"]}</td><td class="n">{v["cut_solved"]} / {v["cut_wrong"]}</td><td class="n">{v["other_solved"]} / {v["other"] - v["other_solved"]}</td><td class="n">{n(v["tokens_in"])}</td><td class="n">{n(int(v["tokens_median"]))}</td></tr>' for c in (5, 10, 15, 20, 30, 45, 60) for v in [C[str(c)]])
def setup(k, name):
    v = out[k]; w = "declared" if k == "finish" else "model"; d = out.get(k + " against long"); return f'<tr><td>{name}</td><td class="n">{v["solved"]}</td><td class="n">{rng(v["range"])}%</td><td class="n">' + (f'{int(d["points"] + .5)} ({rng(d["range"])})' if d else "") + f'</td><td class="n">{v["ends"][w + " solved"]} / {v["ends"][w + " not solved"]}</td><td class="n">{v["calls_median"]:g}</td><td class="n">{v["tokens_in_total"] / 1e6:.1f}</td></tr>'
V["SETUPS"] = setup("long", "long") + setup("say1", "say") + setup("finish", "finish")
sys.stdout.write(re.sub(r"@@([A-Z_0-9]+)@@", lambda m: str(V[m[1]]), sys.stdin.read()))
