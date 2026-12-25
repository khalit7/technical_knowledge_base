"""Fills the @@slots@@ of the page from the kept runs (runs/*.json), the printed files (run/) and reading_time.json.
usage: python3 -B build_lesson.py js   prints window.ED = {...}     python3 -B build_lesson.py   stdin to stdout, slots filled"""
import collections, html, json, pathlib, re, sys
S = pathlib.Path(__file__).resolve().parent; J = lambda n: json.loads((S / "runs" / n).read_text()) if (S / "runs" / n).exists() else None
four, B, X, G, A, C = J("four_forms.json"), J("out_b.json"), J("examples.json"), J("out_replay_patch_b.json"), J("out_a_test.json"), J("out_c_count.json")
FORMS = ("whole", "exact", "patch", "shell"); LINES = (45, 139, 296, 536); e = lambda s: html.escape(s, quote=False); n = lambda x: f"{x:,.0f}"; r1 = lambda x: int(abs(100 * x) + .5) * (1 if x >= 0 else -1)
if sys.argv[1:] == ["js"]:
    say = {"whole": "kiosk/money.py\n(all " + str(four["whole"]["args"]["content"].count("\n")) + " lines of the file, 44 of them as before)", "exact": None, "patch": four["patch"]["args"]["patch"], "shell": four["shell"]["args"]["command"]}
    c = four["whole"]["args"]["content"].split("\n"); i = next(k for k, l in enumerate(c) if ":02d" in l); say["whole"] = "\n".join(["write_file  kiosk/money.py", *c[:3], f"[... {i - 5} lines ...]", *c[i - 2:i + 1], f"[... {len(c) - 1 - i - 1} lines ...]"])
    say["exact"] = f"edit_file  kiosk/money.py\nold: {four['exact']['args']['old']}\nnew: {four['exact']['args']['new']}"; say["patch"] = "apply_patch\n" + say["patch"].rstrip(); say["shell"] = "run_command\n" + say["shell"]
    does = {"whole": "writes the text over the file. It cannot tell whether a line is missing.", "exact": "looks for old, finds it once, in line 18, and puts new in its place.", "patch": "reads that lines 17 to 19 are meant, compares three lines, takes one out and puts one in.", "shell": "starts sed, which replaces {rest} by {rest:02d} in every line that has it. Here that is one line. sed says nothing, neither then nor if it finds none."}
    ed = {"forms": {k: {"tokens": four[k]["tokens"], "text": say[k], "does": does[k]} for k in FORMS}, "grow": {"lines": LINES, "whole": [B[f"whole {l}"]["tokens"] for l in LINES], "exact": [B[f"exact {l}"]["tokens"] for l in LINES], "max": 6000}}
    ed["a"] = {k: {"sub": SUB, "pct": 100 * A[k]["solved"] / A[k]["runs"], "lo": None, "hi": None, "solved": A[k]["solved"]} for k, SUB in zip(FORMS, ("write_file", "edit_file", "apply_patch", "run_command only"))} if A else {k: {"sub": "", "pct": 0, "lo": 0, "hi": 0, "solved": 0} for k in FORMS}
    ed["c"] = C["bars"] if C else []
    print("// written by build_lesson.py from runs/; do not edit\nwindow.ED=" + json.dumps(ed).replace("</", "<\\/") + ";"); sys.exit()
def say(cls, k, t): return f'<div class="ed-say{cls}"><span class="k">{k}</span><pre>{t}</pre></div>'
P = [B[f"patch {l}"] for l in LINES]; ans = collections.Counter()
for p in P:
    for t, c in p["answers"].items(): ans["counts" if "header says" in t else "not" if "not in the file" in t else "ok" if t.startswith("Changed") else "other"] += c
assert sum(ans.values()) == 80, ans
g = [x for x in G if x["gnu"]["ok"]]; T = json.loads((S / "reading_time.json").read_text())
q = X["refused_patch"]; m = re.search(r"--- a/.*?(?=\n</parameter>)", q["reply"], re.S)[0]
code, core = [re.sub(r"(?m)(?<=\s)(#.*)$", r'<span class="c">\1</span>', e((S / "run" / f).read_text().rstrip("\n"))) for f in ("edit_file.py", "edit_core.py")]
tr = (S / "run/try_it.py").read_text()
V = {"READ": T["read"], "ADV": T["adv"], "EDIT": T["edit"], "REFUSED": say("", "The model writes", e(m).replace("@@ -22,7 +22,7 @@", "<mark>@@ -22,7 +22,7 @@</mark>")) + say(" x", "The program answers", e(q["answer"])),
     **{"T_" + k: four[k]["tokens"] for k in FORMS}, "W_LONG": n(B["whole 536"]["tokens"]), "E_LONG": n(B["exact 536"]["tokens"]), "W_SEC": f"{B['whole 536']['seconds']:.0f}", "E_SEC": f"{B['exact 536']['seconds']:.0f}", "KEPT": X["lost"]["kept"],
     "GROWW": ", ".join(n(B[f"whole {l}"]["tokens"]) for l in LINES[:3]) + " and " + n(B["whole 536"]["tokens"]), "GROWE": ", ".join(n(B[f"exact {l}"]["tokens"]) for l in LINES[:3]) + " and " + n(B["exact 536"]["tokens"]),
     "P_OK": ans["ok"], "P_COUNT": ans["counts"], "P_NOT": ans["not"], "P_GIT": sum(x["git"]["ok"] for x in G), "P_RECOUNT": sum(x["recount"]["ok"] for x in G), "G_OK": len(g), "G_WORKS": sum(x["gnu"]["works"] for x in g), "G_BAD": sum(not x["gnu"]["works"] for x in g),
     "SQUARES": "".join(f'<i style="--k:var({c})"></i>' * ans[k] for k, c in (("ok", "--good"), ("counts", "--bad"), ("not", "--c4"), ("other", "--mute"))),
     "CODE": code, "CORE": core, "TRY": e(tr.rstrip("\n")), "TRYOUT": e((S / "runs/try_it_out.txt").read_text().rstrip("\n"))}
try:
    from lesson_results import more; V.update(more(A, C, say, e, n))
except ImportError: pass
src = sys.stdin.read(); miss = {k for k in re.findall(r"@@([A-Z_a-z0-9]+)@@", src) if k not in V}
if miss: print("slots without a value:", sorted(miss), file=sys.stderr)
sys.stdout.write(re.sub(r"@@([A-Z_a-z0-9]+)@@", lambda m: str(V.get(m[1], "[TO COME]")), src))
