"""Fills the @@slots@@ of the page from the kept runs (runs/*.json) and reading_time.json.
usage: python3 -B build_lesson.py js   prints window.DT = {...}     python3 -B build_lesson.py   stdin to stdout, slots filled"""
import html, json, pathlib, re, sys
S = pathlib.Path(__file__).resolve().parent; J = lambda n: json.loads((S / "runs" / n).read_text())
test, prac, ex, sizes, T = J("out_test.json"), J("out_practice.json"), J("examples.json"), J("sizes.json"), json.loads((S / "reading_time.json").read_text())
sys.path.insert(0, str(S / "runs")); e = lambda s: html.escape(str(s), quote=False); n = lambda x: f"{x:,.0f}"
half = lambda x: f"{x:g}"   # a middle between two whole numbers keeps its .5
r0 = lambda x: int(abs(x) + .5) * (1 if x >= 0 else -1); minus = lambda x: f"{x:+d}".replace("-", "−") if x else "0"
M = ex["asked for a missing tool"]; W, LA = test["world"], test["list_a"]; arg = lambda c: c["args"].get("path") or c["args"].get("command") or ""
if sys.argv[1:] == ["js"]:
    four = [[k, test[k]["solved"], *[r0(v) for v in (test[k]["against plain"]["points"], *test[k]["against plain"]["range"])], *[round(v, 2) for v in (test[k]["against plain"]["tokens_ratio"], *test[k]["against plain"]["tokens_range"])]] for k in ("list_a", "part", "full", "shell") if k in test]
    win = {k: [[f'{c["name"]} {arg(c)}'.strip(), str(c["args"].get("first_line", "")), c["tokens_in"]] for c in t["calls"]] + [["", "", t["last_in"]]] for k, t in (("whole", ex["journal_whole"]["1"]), ("part", ex.get("journal_part", {}).get(json.loads((S / "runs/shown.json").read_text())["part"], ex["journal_whole"]["1"])))}
    err = {s: [{"name": c["name"], "arg": arg(c), "result": c["result"]} for c in ex["err"][s]["calls"][2:5]] for s in ex["err"]}
    print("// written by build_lesson.py from runs/; do not edit\nwindow.DT=" + json.dumps({"four": four, "win": win, "err": err, "sizes": sizes}).replace("</", "<\\/") + ";"); sys.exit()
def path(t):
    rows = ""
    for i, c in enumerate(t["calls"], 1):
        bad = c["result"].startswith("Error"); say = c["result"].split("\n")[0]
        say = "there is no such file" if "FileNotFound" in say else "there is no such tool" if "no tool" in say else ""
        rows += f'<li class="{"x" if bad else ""}"><span class="i">{i}</span><span><code>{e(c["name"])}</code> {e(arg(c))}</span><span class="o">{say}</span></li>'
    return f'<ol class="dt-path">{rows}</ol>'
import importlib.util, types
def descriptions():
    """The descriptions as the runs had them, read out of runs/tools3.py without running finch."""
    src = (S / "runs/tools3.py").read_text(); src = src[src.index("def tool("):src.index("def bare(")]; ns = {"finch": types.SimpleNamespace(tool=lambda name, about, **a: {"function": {"name": name, "description": about, "parameters": {"properties": {k: {"description": v} for k, v in a.items()}}}})}; exec(src, ns); return ns
D = descriptions(); show = lambda t: t["function"]["name"] + "\n" + t["function"]["description"] + "".join(f'\n\n{a}: {v["description"]}' for a, v in t["function"]["parameters"]["properties"].items())
wd = re.search(r'tool\("read_file", "([^"]+)", path="([^"]+)"\)', (S / "../../src/world/finch.py").read_text())
sed = ex["sed"]["calls"]; line = next(l for l in sed[10]["result"].split("\n") if "re.sub" in l).strip()
def row(k, label, d): a = d.get("against plain"); return f'<tr><td>{label}</td><td class="n">{d["solved"]}</td><td class="n">' + (f'{minus(r0(a["points"]))} ({minus(r0(a["range"][0]))} to {minus(r0(a["range"][1]))})' if a else "") + f'</td><td class="n">{d["counts"]["errors"]}</td><td class="n">' + (f'{a["tokens_ratio"]:.2f} times ({a["tokens_range"][0]:.2f} to {a["tokens_range"][1]:.2f})' if a else "") + "</td>"
PL = test["plain"]
def pts(x): x = r0(x); return "0 points" if not x else f'{abs(x)} point{"s" if abs(x) != 1 else ""} {"more" if x > 0 else "fewer"}'
def rng(k, a="against plain"): lo, hi = test[k][a]["range"]; return f"from {pts(lo)} to {pts(hi)}"
def tok(k, a="against plain"): d = test[k][a]; return f'{d["tokens_ratio"]:.2f} times ({d["tokens_range"][0]:.2f} to {d["tokens_range"][1]:.2f})'
C = lambda k, c: n(test[k]["counts"].get(c, 0))
auto = {}
for k, tag in (("world", "W"), ("plain", "P"), ("list_a", "LA"), ("part", "PT"), ("full", "FU"), ("shell", "SH")):
    d = test[k]; auto.update({f"{tag}_SOLVED": d["solved"], f"{tag}_TOOLX": C(k, "no such tool"), f"{tag}_FILEX": C(k, "no such file"), f"{tag}_CALLS": half(d["middle"]["calls"]), f"{tag}_READ": n(int(d["middle"]["tokens_in"])), f"{tag}_CUT": C(k, "results cut"), f"{tag}_FULLWIN": C(k, "window full"), f"{tag}_THIRTY": C(k, "30 calls"), f"{tag}_REF": C(k, "refused edits"), f"{tag}_REFNUM": C(k, "refused edits with line numbers in old")})
    if tag not in "WP": auto.update({f"{tag}_RNG": rng(k), f"{tag}_TOK": tok(k), f"{tag}_TOKW": tok(k, "against world"), f"{tag}_PTS": pts(d["against plain"]["points"])})
auto.update(SH_X=f'{test["shell"]["against plain"]["tokens_ratio"]:.2f}', FU_X=f'{test["full"]["against plain"]["tokens_ratio"]:.2f}'); auto["P_RNG"] = rng("plain", "against world")
if (S / "runs/out_fresh.json").exists():
    fr = J("out_fresh.json"); fa = fr["full"]["against plain"]; auto.update(FR_FULL=fr["full"]["solved"], FR_PLAIN=fr["plain"]["solved"], FR_X=f'{fa["tokens_ratio"]:.2f}', FR_PTS=pts(fa["points"]), FR_RNG=f'from {pts(fa["range"][0])} to {pts(fa["range"][1])}', FR_TOK=f'{fa["tokens_ratio"]:.2f} times ({fa["tokens_range"][0]:.2f} to {fa["tokens_range"][1]:.2f})', FR_TOOLX=n(fr["full"]["counts"]["no such tool"]), FR_PTOOLX=n(fr["plain"]["counts"]["no such tool"]), OV_EQUAL=J("out_overlap.json")["equal"], OV_FIRST=J("out_overlap.json")["same first reply"])
names = {"plain": "plain", "list_a": "list_files", "list_b": "list_directory", "shell": "shell", "part": "parts", "terse": "terse", "helpful": "helpful", "bare": "bare", "full": "full"}
chosen = J("chosen.json")["chosen"]; tcol = [("world", "plain, first run"), ("plain", "plain again")] + [(k, names[k]) for k in ("list_a", "part", "full", "shell")]; tcol = [c for c in tcol if c[0] in test]
trow = lambda label, f: f"<tr><td>{label}</td>" + "".join(f'<td class="n">{f(test[k])}</td>' for k, _ in tcol) + "</tr>"
cnt = lambda key: (lambda d: n(d["counts"].get(key, 0)))
kinds = {"one": "one mistake", "several": "several places", "feature": "a new feature", "misleading": "misleading", "cheat": "tempts to cheat", "long": "long material"}
V = {**auto, "READ": T["read"], "ADV": T["adv"], "PATH_PLAIN": path(ex["path_plain"]), "PATH_LIST": path(ex["path_list"]), "LISTING": e("\n".join(next(c for c in ex["path_list"]["calls"] if c["name"] == "list_files")["result"].split("\n")[:12]) + "\n..."),
     
     "MISS_OK": M["with"][0], "MISS_P": r0(100 * M["with"][0] / M["with"][1]), "NOMISS_OK": M["without"][0], "NOMISS_P": r0(100 * M["without"][0] / M["without"][1]), "D_BARE": "read_file\n\npath", "D_OURS": e(f"read_file\n{wd[1]}\n\npath: {wd[2]}"), "D_FULL": e(show(D["FULL"][0])), "FULL": "".join(f'<pre class="dt-code" style="white-space:pre-wrap">{e(show(t))}</pre>' for t in D["FULL"]),
     "SED_CMD": e(sed[8]["args"]["command"]), "SED_LINE": e(line), **{f"E_{k}": f'{prac[s]["counts"]["next call also an error"]} of {prac[s]["counts"]["errors with a next call"]}' for k, s in (("PLAIN", "plain"), ("HELP", "helpful"))},
     "E_SOLVED": f'"Error": {prac["terse"]["solved"]}, finch\'s own: {prac["plain"]["solved"]}, helpful: {prac["helpful"]["solved"]}, each', "PRACTICE": "".join(row(k, names[k], prac[k]) + f'<td style="white-space:nowrap">{"to the test" if k in chosen else ""}</td></tr>' for k in names),
     "T_HEAD": "".join(f'<th class="n">{h}</th>' for _, h in tcol), "T_ROWS": trow("tries solved, of 230", lambda d: d["solved"]) + "".join(trow(lab, lambda d, a=a: f'{minus(r0(d[a]["points"]))} ({minus(r0(d[a]["range"][0]))} to {minus(r0(d[a]["range"][1]))})' if a in d else "") for a, lab in (("against plain", "difference in points against plain again (same batch)"), ("against world", "... against plain, first run"), ("against both", "... against both plain runs together"))) + "".join(trow(lab, lambda d, a=a: f'{d[a]["tokens_ratio"]:.2f} ({d[a]["tokens_range"][0]:.2f} to {d[a]["tokens_range"][1]:.2f})' if a in d else "") for a, lab in (("against plain", "tokens read in all, times plain again"), ("against world", "... times plain, first run")))
     + trow("middle try: calls", lambda d: half(d["middle"]["calls"])) + trow("middle try: tokens read", lambda d: n(int(d["middle"]["tokens_in"]))) + trow("middle try: tokens written", lambda d: n(int(d["middle"]["tokens_out"]))) + trow("calls in all", cnt("calls")) + trow("calls to a tool that does not exist", cnt("no such tool")) + trow("calls for a file that does not exist", cnt("no such file")) + trow("edits refused by edit_file", cnt("refused edits")) + trow("... with line numbers copied into the old text", cnt("refused edits with line numbers in old")) + trow("results cut at 20,000 characters", cnt("results cut")) + trow("tries stopped: window full", cnt("window full")) + trow("tries stopped: 30 calls", cnt("30 calls")) + trow('tries that ended as "done"', cnt("finished")) + trow('... of these not solved', cnt("finished, not solved")) + "".join(trow(f"solved: {lab}", lambda d, k=k: f'{d["by_kind"][k][0]} of {d["by_kind"][k][1]}') for k, lab in kinds.items()),
     **json.loads((S / "runs/words.json").read_text())}
sys.stdout.write(re.sub(r"@@([A-Z_0-9]+)@@", lambda m: str(V[m[1]]), re.sub(r"@@([A-Z_0-9]+)@@", lambda m: str(V[m[1]]), sys.stdin.read())))
