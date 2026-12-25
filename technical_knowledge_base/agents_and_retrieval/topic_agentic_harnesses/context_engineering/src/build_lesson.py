"""Fills the @@slots@@ of the page from runs6/facts6.json, the world's tiny run and reading_time.json.
usage: python3 -B build_lesson.py js   prints window.CW = {...}     python3 -B build_lesson.py   stdin to stdout, slots filled"""
import html, json, pathlib, re, sys
S = pathlib.Path(__file__).resolve().parent; F = json.loads((S / "runs6/facts6.json").read_text()); tiny = json.loads((S.parents[1] / "src/world/out/tiny.json").read_text())
e = lambda s: html.escape(s, quote=False); n = lambda x: f"{x:,.0f}"; K = F["kept"]
if sys.argv[1:] == ["js"]:
    w = K["written-twice_1"]["replies"]; g = K["written-twice_1"]["grew"][0]; two = [dict(w[0], say="before reply 1: the task"), dict(w[1], say="before reply 2: the journal"), dict(front=w[1]["front"], own=w[1]["own"] + w[1]["out"], res=w[1]["res"] + g, say="before reply 3: the journal twice")]
    say = json.loads((S / "runs6/long_say.json").read_text()); hour = K["hour-totals_1"]["replies"]; assert len(say) == len(hour) == 30
    full = [dict(name=f"{a['task']} {a['run']}", passed=a["passed"], replies=a["replies"], **a["parts"]) for a in sorted(F["records"]["full"], key=lambda a: (a["replies"], a["task"], a["run"]))]
    z = F["setups"]; D = dict(two=two, long=[dict(front=a["front"], own=a["own"], res=a["res"], read=a["read"], say=t) for a, t in zip(hour, say)], tiny=[dict(read=a["read"], cached=a["cached"]) for a in K["five-cents_1"]["replies"]], full=full)
    row = lambda name, k: [name, z[k]["passed"], z[k]["share"], z[k]["range"]]
    if "replay" in F: D["replay"] = {v: F["replay"][v]["hour"] for v in ("fixed", "front", "end")}
    if "pad" in z: D["pad"] = [row("as always", "20000"), row("with other code in front", "pad")]
    if "cap500" in z and "cap2000" in z: D["caps"] = [row("first 20,000 characters", "20000"), row("first 2,000", "cap2000"), row("first 500", "cap500")] + ([row("first 2,000, and how to get the rest", "note2000")] if "note2000" in z else [])
    print("// written by build_lesson.py; do not edit\nwindow.CW=" + json.dumps(D).replace("</", "<\\/") + ";"); sys.exit()
def box(k, who, tok, text, cut=170): t = text.strip("\n"); t = t if len(t) <= cut else t[:cut].rstrip() + " ..."; return f'<div style="--k:var({k})"><span class="k">{who}</span><span class="n">{tok}</span><pre>{e(t)}</pre></div>'
R = tiny["replies"]; g = K["five-cents_1"]["grew"]; tools = "\n".join(f"{t['name']}: {t['about']}" for t in tiny["tools"]); clean = lambda t: re.sub(r"</?(tool_call|function|parameter)[^>]*>\n?", "", t)
def call(r): c = r["calls"][0]; return c["name"] + ": " + ", ".join(str(v) for v in c["args"].values())
OPEN = '<div class="cw-op">' + box("--c6", "tool descriptions, written by us", tiny["tools_tokens"], tools) + box("--c6", "standing text, written by us", tiny["system"]["tokens"], tiny["system"]["text"]) + box("--c4", "the task, written by the person", tiny["task"]["tokens"], tiny["task"]["text"])
for r, a, k in zip(R, g, range(1, 4)): OPEN += box("--c1", f"reply {k}, written by the model", r["tokens_out"], call(r)) + box("--c5", f"result, added by the program", a, r["calls"][0]["result"], 150)
OPEN += "</div>"
T = json.loads((S / "reading_time.json").read_text()); V = {"READ": T["read"], "ADV": T["adv"], "OPEN": OPEN}
def rng(x): return f"{x[0] * 100:.0f} to {x[1] * 100:.0f}"
for a in ("A1MORE", "A4", "PADASIDE", "CAPASIDE", "FRONTASIDE", "NOTEROW"): V[a] = ""
t = sys.stdin.read()
for _ in range(2): t = re.sub(r"@@([A-Z_0-9]+)@@", lambda m: str(V[m[1]]), t)
sys.stdout.write(t)
