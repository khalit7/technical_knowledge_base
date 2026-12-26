"""Fills the page. usage: python3 -B build_lesson.py js   prints window.DA = {...};   python3 -B build_lesson.py   stdin to stdout: @@SLOTS@@, [[L5#anchor|text]] lesson links, {{text|url}} links."""
import json, pathlib, re, sys
S = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(S)); from facts import ROWS, WHY, MAIN, MORE, HM, NO, LESS
J = lambda n: json.loads((S / n).read_text()); L = J("lessons.json"); W = J("waits.json")
pts = lambda a, b, n: round(100 * (b - a) / n, 1)
why = lambda t: next(v for k, v in WHY.items() if t.startswith(k)); assert len(WHY) == len(ROWS)
main = [next(r for r in ROWS if r[1].startswith(k)) for k in MAIN]
NAME = ["Tools and a loop", "The loop left free", "A summary when the window is full", "Every reply forced to be a tool call", "Results cut at 500 characters", "Its own test first", "A tool that lists the files", "A to-do list as a tool"]
if sys.argv[1:] == ["js"]:
    print("// written by build_lesson.py from facts.py; do not edit\nwindow.DA=" + json.dumps({"rows": [[r[0], n, r[2], [[round(100 * a / r[6]), round(100 * b / r[6])] for a, b in r[5]], 9 if r[6] == 230 else 16] for r, n in zip(main, NAME)]}) + ";"); sys.exit()
NOTE = {"cm-comp": "<br><small>small, but a second run showed it again</small>", "pw-plan": "<br><small>ran once</small>"}  # why a gap inside the grey counts, or not
V = {MORE: "up", HM: "no", NO: "no", LESS: "dn"}; HEAD = {MORE: "More tasks solved", HM: "More, but no verdict", NO: "Cannot tell", LESS: "Fewer tasks solved"}
runs = lambda r: "; ".join(f"{a} &rarr; {b}" for a, b in r[5]) + (f" <small>of {r[6]}</small>" if r[6] != 230 else "")
out, last = [], None
for r in sorted(ROWS, key=lambda r: [MORE, HM, NO, LESS].index(r[0])):
    g, text, l, anc, base, _, n, verdict, price, _ = r; p, w = why(text)
    if g != last: out.append(f'<tr class="grp"><td colspan="7">{HEAD[g]}</td></tr>'); last = g
    out.append(f'<tr><td>{text}</td><td data-l="compared with">{base}</td><td class="n" data-l="solved">{runs(r)}</td><td data-l="points (range)">{p}</td><td data-l="verdict"><span class="da-v {V[g]}">{verdict}</span>{"<br><small>" + w + "</small>" if w else ""}</td><td data-l="tokens read">{price}</td><td data-l="shown in">[[L{l}#{anc}]]</td></tr>')
sg = lambda v: ("+" if v > 0 else "&minus;") + f"{abs(v):.0f}"
short, last = [], None
for r in main:
    v = "cannot tell" if r[0] == NO else "a gain" if r[0] == MORE else "a loss"
    g = v == "cannot tell"
    if g != last: short.append(f'<tr class="grp"><td colspan="5">{"We cannot tell" if g else "A gain or a loss"}</td></tr>'); last = g
    short.append(f'<tr><td>{r[1]}</td><td data-l="compared with">{r[4].split(";")[0] if r[3] != "cm-comp" else r[4]}</td><td class="n" data-l="points of 100">{", then ".join(sg(100 * (b - a) / r[6]) for a, b in r[5])}</td><td data-l="verdict"><span class="da-v {V[r[0]]}">{v}</span>{NOTE.get(r[3], "")}</td><td data-l="shown in">[[L{r[2]}#{r[3]}]]</td></tr>')
def fill(v):
    t = v[v["use"]]
    for k, x in v.get("n", {}).items(): t = t.replace(f"${k}$", x)
    return t
REPO = dict(cx="https://github.com/openai/codex/blob/d27764b82f7118f674371e6d6e76271d9d606edb/", gm="https://github.com/google-gemini/gemini-cli/blob/b460678f3db508407554afd604cc9d6635becb2a/", oc="https://github.com/anomalyco/opencode/blob/aec0b9a6d8898f68f923aaf08b7306d931fd9d76/", ai="https://github.com/Aider-AI/aider/blob/5dc9490bb35f9729ef2c95d00a19ccd30c26339c/", oh="https://github.com/OpenHands/software-agent-sdk/blob/54daf056bd863bb46f922a2fe9324dd736b37ff6/", ms="https://github.com/SWE-agent/mini-swe-agent/blob/a83fcae82d2a08f0ee0c688f9d137b3566c097f8/")
slots = {**{k.upper(): v for k, v in J("reading_time.json").items()}, "PARTS": "\n".join(out), "SHORT": "\n".join(short), "NCOMP": str(len(ROWS)), **{k: f"<!-- WAITS for lesson {v['lesson']}: src/waits.json {k} -->" + fill(v) for k, v in W.items() if k != "_how"}}
s = sys.stdin.read()
s = re.sub(r"@@([A-Z_0-9]+)@@", lambda m: slots[m[1]], s)
A = '<a class="ls" href="%s" target="_blank" rel="noopener noreferrer">%s</a>'
def les(m):
    d = L[m[1]]; t = m[3] or "lesson " + m[1]
    return A % (f"https://app.notion.com/p/{d['id']}{m[2] or ''}", t) if d["live"] else f'<span class="ls">{t}</span>'
s = re.sub(r"\[\[L(\d+)(#[\w-]+)?(?:\|([^\]]+))?\]\]", les, s)
def link(m):
    t, u = m[1], m[2]; k = re.fullmatch(r"#(t-[\w-]+)", u)
    if k: return f'<a href="#" data-tab="{k[1]}">{t}</a>'
    u = re.sub(r"^n:", "https://app.notion.com/p/", u); u = re.sub(r"^(cx|gm|oc|ai|oh|ms):", lambda q: REPO[q[1]], u); return f'<a href="{u}" target="_blank" rel="noopener noreferrer">{t}</a>'
s = re.sub(r"\{\{([^|{}]+)\|([^{}]+)\}\}", link, s)
for bad in (r"\{\{", r"\[\[L", "@@[A-Z_0-9]+@@", chr(0x2014)):
    if q := re.search(bad, s): i = q.start(); print("LEFT IN PAGE", repr(s[max(0, i - 60):i + 80]), file=sys.stderr)
sys.stdout.write(s)
