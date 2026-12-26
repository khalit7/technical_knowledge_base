"""Fills the @@slots@@ of the page and writes the lesson's data for its figures, from the kept counts (screen/out, wake/out) and the printed code (run/).
usage: python3 -B build_lesson.py js   prints window.PA = {...}     python3 -B build_lesson.py   stdin to stdout, slots filled"""
import html, json, pathlib, re, sys
S = pathlib.Path(__file__).resolve().parent; J = lambda n: json.loads((S / n).read_text()); e = lambda s: html.escape(str(s), quote=False)
sys.path.insert(0, str(S / "run")); sys.dont_write_bytecode = True
A, B, days = J("screen/out/summary.json"), J("wake/out/summary.json"), J("wake/out/days.json"); LOOK = A["tokens of one look"]; PAGES = LOOK["pages of our own, whole"]
NAMES = {l.split(",")[0]: l.split(",")[1] for l in (S.parent.parent / "src/world/project/data/products.csv").read_text().splitlines()[1:]}
if sys.argv[1:] == ["js"]:
    def day(rec):      # o: a needed order was among them; r: only orders made before; u: only orders nobody needed; q: no order
        have, out = set(), []
        for x in rec["wakes"]:
            low = [f"{NAMES[k]} ({v})" for k, v in x["shelf"].items() if v < 5]; k = "q"
            for o in x["orders"]:
                c = o["code"]; new = "r" if c in have else "o" if x["shelf"][c] < 5 else "u"; have |= {c} if new == "o" else set(); k = max(k, new, key="quro".index)
            out.append({"at": x["at"], "k": k, "low": low, "did": [f"orders {o['count']} {NAMES[o['code']]} ({x['shelf'][o['code']]} there)" for o in x["orders"]], "said": re.sub(r"<tool_call>.*", "", x["said"], flags=re.S).strip()[:220] or "Writes new notes; orders nothing.", **({"notes": x["notes"][:420]} if "notes" in x else {})})
        return out
    n, m = day(days["nothing"]), day(days["notes"])
    form = PAGES["agent_security"]
    print("// written by build_lesson.py from wake/out and screen/out; do not edit\nwindow.PA=" + json.dumps({"day_nothing": n, "day_notes": m, "sel0": len(n) - 1, "sel1": next(i for i, x in enumerate(m) if x["at"] == "15:30"),
        "screen": {"look": [["the form, as a picture", LOOK["picture 1280 x 800, Qwen3.5 (one per 32 x 32 pixels)"], "var(--c5)"], ["the form, as a picture twice as wide and high", LOOK["picture 2560 x 1600, Qwen3.5"], "var(--c5)"], ["the form, as a tree", LOOK["tree of the form"], "var(--c1)"], ["a long page, its first screen as a picture", LOOK["picture 1280 x 800, Qwen3.5 (one per 32 x 32 pixels)"], "var(--c5)"], ["the long page, whole, as a tree", form["tokens"], "var(--c1)"]],
                   "ways": {w: {"p": A[w]["p, clicks that did no harm"], "by": {k: v["solved"] for k, v in A[w]["by length"].items()}} for w in ("picture", "large", "tree", "bare")}}}, ensure_ascii=False).replace("</", "<\\/") + ";"); sys.exit()
from gate import UNDO, decide
col = lambda t: re.sub(r"(?m)(?<=\s)(#.*)$", r'<span class="c">\1</span>', e(t.strip("\n")))
gate, T = (S / "run/gate.py").read_text(), J("reading_time.json")
cut = lambda a, b=None: gate[gate.index(a):gate.index(b) if b else None]
V = {"READ": T["read"], "ADV": T["adv"], "DECIDE": col(cut("def decide", "UNDO =")), "ANSWER": col(cut("UNDO =")),
     "DECISIONS": "\n".join(f'<tr><td>{e(a.replace("_", " "))}</td>' + "".join(f'<td class="{decide(a, "", w, [], 3)}">{decide(a, "", w, [], 3)}</td>' for w in ("the owner", "the clock", "another sender")) + "</tr>" for a in UNDO)}
V |= {f"ORD_{w}": f"{sum(B[w][k] for k in ('made_once_or_more', 'made_again', 'not_wanted')):,}" for w in ("nothing", "notes", "list", "code")}
WA, WB = ("picture", "large", "tree", "bare"), ("nothing", "notes", "list", "code"); td = lambda xs: "".join(f'<td class="n">{f"{x:,}" if isinstance(x, int) else x}</td>' for x in xs); sg = lambda x: f"{x:+.0f}".replace("-", "−")
for k, r in ((k, v) for k, v in A.items() if " minus " in k): V["RNG_" + k.replace(" minus ", "_")] = f'{sg(r["points"])}</td><td class="n">{sg(r["range"][0])} to {sg(r["range"][1])}</td>'
for w in WA: q = [A[w]["by length"][n]["solved"] for n in ("3", "5", "8", "11", "14")]; V["SHORT_" + w], V["LONG_" + w] = sum(q[:2]), sum(q[2:])
for w in ("large", "tree"): V["EXP_" + w] = round(sum(20 * A[w]["p, clicks that did no harm"] ** n for n in (3, 5, 8, 11, 14)))
V |= {"BYLEN": td(", ".join(str(v["solved"]) for v in A[w]["by length"].values()) for w in WA), "LIMIT": td(A[w]["ends"].get("limit", 0) for w in WA), "WAKE_QUIET": td(f'{B[w]["quiet_when_nothing_to_do"]} of {B[w]["nothing_to_do"]}' for w in WB)}
V |= {"ROW_" + k: td(A[w][k] for w in WA) for k in ("nothing hit", "tokens read per solved order")} | {"WAKE_" + k: td(B[w][k] for w in WB) for k in ("made_once_or_more", "first_order_right_count", "made_again", "not_wanted", "tokens_in")}
import importlib.util as iu
sp = iu.spec_from_file_location("wake_run", S / "wake/run.py"); wr = iu.module_from_spec(sp); sp.loader.exec_module(wr); w31 = days["notes"]["wakes"][31]; shelf = [f"{c} {n}: {w31['shelf'][c]}" for c, n in wr.NAMES.items()]
V["WAKETEXT"] = e(wr.system("notes") + f"\n\nWake-up at {w31['at']}.\n\nYour notes:\n{w31['notes']}\n\nOn the shelf:\n" + "\n".join(shelf))
V["TREE_PART"] = e("\n".join((S / "screen/out/tree_fig.txt").read_text().splitlines()[i] for i in (19, 20, 21, 22, 23, 57, 59)))
def fill(m):      # @@NAME@@, or @@A.large.solved@@ (A: the form, B: the clock, D: orders on the day shown), with |% for a share in whole percent of 1
    k, _, f = m[1].partition("|")
    if k in V: return str(V[k])
    if k.startswith("D."): return str(sum(len(x["orders"]) for x in days[k[2:]]["wakes"]))
    if k[:2] not in ("A.", "B."): return m[0]
    v = {"A": A, "B": B}[k[0]]
    for part in k[2:].split("."): v = v[part]
    return f"{100 * v:.0f}" if f == "%" else f"{v:,}" if isinstance(v, int) else f"{v:g}"
sys.stdout.write(re.sub(r"@@([^@\n]+)@@", fill, sys.stdin.read()))
