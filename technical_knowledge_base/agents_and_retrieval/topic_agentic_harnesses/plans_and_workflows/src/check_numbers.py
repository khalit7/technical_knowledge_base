"""The numbers in the text against runs/out.json and the kept records; the printed path against the record; quotes against the records. usage: python3 -B src/check_numbers.py (exit 1 on a problem)"""
import html, json, pathlib, re, subprocess, sys
S = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(S / "runs")); import planted
page = (S.parent / "index.html").read_text(); body = re.sub(r"<script.*?</script>|<style.*?</style>", " ", page, flags=re.S); T = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", "", body.replace("<br>", " "))))
O = json.loads((S / "runs/out.json").read_text()); s, c = O["small"], O["coder"]; bad = 0; r0 = lambda x: int(x + .5) if x >= 0 else -int(-x + .5)
rec = lambda n: [json.loads(x) for x in (S / "runs/examples" / n).read_text().split("\n") if x]
def has(t, why):
    global bad
    t = re.sub(r"\s+", " ", t)
    if t not in T: bad += 1; print("NOT ON THE PAGE", why, "|", t)
def eq(a, b, why):
    global bad
    if a != b: bad += 1; print("DIFFERS", why, a, b)
rg = lambda d, a=1: [r0(x) for x in (d["range"] if a > 0 else [-d["range"][1], -d["range"][0]])]
p, x, t, P = s["plain"], s["path"], s["todo"], s["planted"]
eq([p["solved"], x["solved"], t["solved"], p["of"]], [108, 44, 91, 230], "three set-ups"); eq([r0(s["path minus plain"]["points"]), *rg(s["path minus plain"], -1)], [-28, 19, 37], "path minus loop"); has("28 points less than the loop", "path")
eq([round(x["sum"]["tin"] / 44, -3), round(p["sum"]["tin"] / 108, -3)], [69000, 243000], "tokens per solved try"); eq(round(p["sum"]["tin"] / x["sum"]["tin"]), 9, "a ninth"); eq([x["never"], p["never"]], [30, 13], "tasks never solved")
j = s["path, then loop"]; eq([j["solved"], round(j["sum"]["tin"] / 230, -3), r0(j["minus plain"]["points"]), *rg(j["minus plain"], -1)], [84, 74000, -10, 3, 17], "path, then loop"); eq(x["how"]["tests pass, not solved"], 110, "quiet and unsolved"); eq(round(1 - j["sum"]["tin"] / p["sum"]["tin"], 1) in (.3, .4), True, "a third cheaper")
eq([x["per task"][k] for k in ("five-cents", "empty-name")] + [p["per task"]["empty-name"]], [4, 0, 5], "the two tasks"); q = t["plans"]; eq([230 - q["wrote one"], q["done, steps still open"], q["done and a plan"]], [86, 53, 103], "use of the to-do tool")
eq([P["right"]["solved"], P["plain"]["solved"], P["wrong"]["solved"], P["plain"]["of"]], [87, 62, 25, 120], "planted"); eq([r0(P["right minus none"]["points"]), *rg(P["right minus none"]), r0(P["wrong minus none"]["points"]), *rg(P["wrong minus none"])], [21, 1, 40, -31, -45, -17], "planted differences"); eq([P["right"]["median"]["calls"], P["plain"]["median"]["calls"]], [13, 17], "calls")
w = P["wrong file"]; eq([w["wrong"]["changed that file"], w["plain"]["changed that file"], w["wrong"]["others solved"], w["plain"]["others solved"], w["tries"]], [54, 19, 7, 40, 100], "the file of the wrong plan"); eq(P["wrong"]["per task"]["all-points-gone"], 5, "half of ten")
for k in ("right", "wrong"): has(planted.text("two-breakfasts", k).strip(), "plan " + k)
end = lambda n: next(e["reply"] for e in rec(n) if e["kind"] == "end"); a = end("wrong_two-breakfasts_25.jsonl"); eq(all(z in a for z in ("The current implementation already correctly handles adding multiple units of the same product.", "The issue described in the task appears to already be resolved")), True, "quote, wrong plan")
eq("The implementation is correct as-is." in end("todo_order-list_23.jsonl"), True, "quote, to-do"); eq(rec("todo_order-list_23.jsonl")[-1]["changed"], {}, "nothing changed"); eq("FAILED (failures=4)" in next(e for e in rec("path_five-cents_21.jsonl") if e["kind"] == "check")["result"], True, "four tests fail")
eq([e["args"]["path"] for e in rec("path_empty-name_21.jsonl") if e["kind"] == "tool"], ["kiosk/money.py", "data/new_prices.csv", "data/products.csv", "data/journal.log", "kiosk/money.py"], "opening table"); eq([rec(f)[-1]["passed"] for f in ("path_five-cents_22.jsonl", "path_five-cents_21.jsonl", "path_empty-name_21.jsonl", "plain_empty-name_21.jsonl", "todo_order-list_23.jsonl", "wrong_two-breakfasts_25.jsonl", "wrong_all-points-gone_21.jsonl")], [True, False, False, True, False, False, True], "results of the examples")
has((S / "run/fixed_path.py").read_text(), "the printed path"); r = subprocess.run([sys.executable, "-B", str(S / "run/test_fixed_path.py"), str(S / "runs/examples/path_five-cents_22.jsonl")], capture_output=True, text=True); eq(r.returncode, 0, "the printed path runs: " + r.stderr[-200:])
ro = json.loads((S / "runs/read_out.json").read_text()); eq([ro["unsolved, all read"], ro["unsolved"], ro["first plan after the first change"]], [170, 186, 39], "files read, first plans")
F = json.loads((S / "runs/first_change.json").read_text()); eq([F["replay ends as recorded"], F["solved"], F["first change right, solved"], F["first change right"], F["solved only by a later change"], F["of these with a command between"], F["calls before the first change, median"]], [230, 108, 71, 71, 37, 29, 7], "the loop's first change")
eq(sorted(r["first"] for r in F["rows"] if r["task"] == "empty-name" and r["solved"]), [False, False, True, True, True], "price list: three at the first change"); eq(p["nothing changed"], 14, "loop, nothing changed"); eq(r0(100 * (88 - 44) / 230), 19, "against 88")
eq([w["wrong"]["of these solved"], w["plain"]["of these solved"]], [5, 7], "solved with the named file changed"); eq(sum(P["right"]["per task"][k] < P["plain"]["per task"][k] for k in P["right"]["per task"]), 4, "tasks worse with a right plan")
for z in ("in 71 tries, against 44 on the path", "37 more tries became right only through a later change", "In 29 of them", "13 tasks were never solved", "87 with the right plan, 62 without a plan, 25 with the wrong one", "54 (5)", "13 (7)", "33 (0)", "19 (7)", "71 (40)", "10 (0)", "only 14 of its 230 tries", "in 86 of its 230 tries"): has(z, "text: " + z)
eq(ro["named file changed: another needed file too, solved of these, solved of the others"], {"wrong": [6, 5, 0], "plain": [7, 7, 0]}, "first column of section 5"); has("6 and 7 of them", "first column"); eq(sorted(r["calls_before"] for r in F["rows"] if r["first"])[35], 8, "calls before a right first change"); eq(r0(100 * 88 / 230), 38, "88 as a share")
eq(subprocess.run(["node", str(S / "run/test_missing.mjs")], capture_output=True).returncode, 0, "the lines of section 8")
if "todo" in c: exec((S / "check_coder.py").read_text())
else: bad += 1; print("NO CODER RUNS YET")
print("problems", bad); sys.exit(bool(bad))
