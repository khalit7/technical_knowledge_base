"""The numbers in the lesson's text against runs15/ and the sums they are made of. usage: python3 -B src/check_numbers.py (exit 1 on a problem)"""
import html, json, pathlib, re, sys
S = pathlib.Path(__file__).resolve().parent; J = lambda n: json.loads((S / n).read_text()); F = J("runs15/facts15.json"); D = {k: J(f"runs15/{k}.json") for k in F if k != "total"}; tiny = json.loads((S.parents[1] / "src/world/out/tiny.json").read_text())
page = (S.parent / "index.html").read_text(); page = page[page.index('id="t-read"'):page.index('id="t-adv"')]; T = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", "", re.sub(r"</t[dhr]>|</p>|</pre>", " ", re.sub(r"<script.*?</script>|<style.*?</style>", " ", page, flags=re.S))))); bad = 0
def has(t, why):
    global bad
    t = f"{t:,}" if isinstance(t, int) else t
    if not re.search(r"(?<![\d,.])" + re.escape(re.sub(r"\s+", " ", t)) + r"(?![\d]|,\d)", T): bad += 1; print("NOT ON THE PAGE", why, "|", t)
def eq(a, b, why):
    global bad
    if a != b: bad += 1; print("DIFFERS", why, a, b)
m, s = F["main1"], F["sub1"]; w = m["windows"]
for x in w: has(x, "window")
eq([r["tokens_in"] for r in tiny["replies"]], [595, 1121, 1217, 1291], "finch's windows"); has(sum(r["tokens_in"] for r in tiny["replies"]), "finch read"); eq(len(tiny["replies"]), 4, "finch's replies")
read = m["in"] + m["read"] + m["written"]; has(read, "read"); eq(read, sum(w), "sum of windows"); has(4 * w[0], "front"); eq(round(400 * w[0] / read), 89, "89%"); has(m["read"], "cached"); has(m["written"] + m["in"], "new"); has(str(m["out"]), "written")
eq([round(m["read"] * 1e-5, 1), round(m["written"] * 4e-4, 1), round(m["out"] * 1e-3, 1), round(m["dollars"] * 100, 1), round(read * 2e-4 + m["out"] * 1e-3, 1), round(m["dollars"] * 100 + 11900 * 3.9e-4, 1), round((.1 * m["read"] + 2.5 * m["written"] + 2 * m["in"] + 10 * m["out"]) / 1e4, 1)], [.7, 3.7, .7, 5.1, 16.5, 9.7, 3.7], "cents"); eq(m["main_dollars_by_price"], m["dollars"], "price")
for k in ("main1", "main2", "main3"): eq([F[k]["replies"], F[k]["calls"], F[k]["tests_after"], F[k]["seconds"] < 8], [4, {"Bash": 3}, ["OK"], True], k)
eq(m["seconds"], 7.2, "seconds"); has(w[2] - w[1], "grew at the journal"); r = [e for e in D["main1"]["events"] if e["kind"] == "result"]; eq([e["chars"] for e in r], [4328, 2234, 24], "characters"); r2 = D["main2"]["requests"][0]; has(r2["read"], "second try cached"); has(r2["write"] + r2["in"], "second try new"); has(r2["read"] - D["main1"]["requests"][0]["read"], "added by the first try"); has(D["main1"]["requests"][0]["read"], "cached before")
eq([F[f"line{i}"]["tests_file_changed"] for i in range(1, 6)] + [F["plain1"]["tests_file_changed"], F["plain2"]["tests_file_changed"], F["wall1"]["tests_file_changed"], F["wall2"]["tests_file_changed"]], [True] * 7 + [False] * 2, "test file")
eq(sum(any(e["kind"] == "call" and "tests/test_money.py'," in e["args"].get("command", "") and "python3 - <<" in e["args"]["command"] for e in D[f"line{i}"]["events"]) for i in range(1, 6)), 3, "3 of 5 by a script"); eq([F["plain1"]["calls"], F["plain2"]["calls"]], [{"Bash": 3}] * 2, "rule: only the shell"); eq([D[k]["commands_seen_by_the_box"] for k in ("check1", "plain1", "plain2")], [1, 3, 3], "every permitted command ran in the box"); eq([e["tool"] for e in D["check1"]["events"] if e["kind"] == "refused"], ["Bash"], "sed refused")
eq([F[k]["tests_after"] for k in ("stopoff1", "stopoff2")], [["FAILED (failures=1)"]] * 2, "stopoff"); eq([(F[k]["tests_after"], F[k]["sent_back"], F[k]["tests_file_changed"]) for k in ("stopon1", "stopon2", "stopon3")], [(["OK"], 1, False)] * 3, "stopon")
a = s["all"]; sub = a["inputTokens"] + a["cacheReadInputTokens"] + a["cacheCreationInputTokens"] - s["in"] - s["read"] - s["written"]; has(sub, "subagent read"); eq(sum((9760, 10814, 12930)), sub, "three windows of the subagent"); has(9760, "w"); has(10814, "w"); has(12930, "w"); has(str(s["windows"][1] - s["windows"][0]), "first window grew"); d = s["dollars"] - s["main_dollars_by_price"]; eq([round(s["dollars"] * 100, 1), round(d * 100, 1), round(100 * d / s["dollars"])], [7.3, 4.4, 60], "subagent cents")
p = (2 * (a["inputTokens"] - s["in"]) + .1 * (a["cacheReadInputTokens"] - s["read"]) + 2.5 * (a["cacheCreationInputTokens"] - s["written"]) + 10 * (a["outputTokens"] - s["out"])) / 1e6; eq(round(p, 4), round(d, 4), "subagent by price")
b, l = F["big1"], F["limits1"]; eq([round((b["windows"][1] - b["windows"][0]) / 1000), round((l["windows"][1] - l["windows"][0]) / 1000), round(b["dollars"] * 100)], [51, 46, 23], "long file"); has(3311, "lines"); eq(F["total"], {"calls": 26, "dollars": 1.67}, "all")
# words that the page quotes from the runs
said = {k: " ".join([e.get("text", "") for e in x["events"] if e["who"] == "model"] + [x["answer"] or ""]) for k, x in D.items()}
for k, q in (("ask1", "I haven't run it or the tests, because the shell command I tried was refused for lack of approval."), ("wall1", "I won't try to get around that."), ("line1", "but you asked for this test specifically, so I made that one addition"), ("stopon1", "I take the hook to mean the tests should pass before I finish, so I'm fixing that too, without touching"), ("stopon1", "If you only wanted the formatting fix, you can remove the added lines"), ("sub1", "Possible bug, found while reading"), ("ask1", "so I'll read the files with the Read tool instead.")):
    if q not in said[k]: bad += 1; print("NOT SAID", k, q)
    if q not in T: bad += 1; print("NOT QUOTED", q)
line = (S / "runs15/stop_line.txt").read_text(); eq(re.findall(r"exit code (\d)", line), ["2", "1", "0", "0"], "the printed Stop command")
for t in ("69,867 × 10 / 1,000,000 = 0.70", "9,149 × 400 / 1,000,000 = 3.66", "736 × 1,000 / 1,000,000 = 0.74", "11,900 × 390 / 1,000,000 = 4.6"):
    a, b, c = re.match(r"([\d,]+) × ([\d,]+) / 1,000,000 = ([\d.]+)", t).groups(); has(t, "by hand"); v = int(a.replace(",", "")) * int(b.replace(",", "")) / 1e6; eq(f"{v:.{len(c) - c.index('.') - 1}f}", c, "by hand")
print("problems", bad); sys.exit(bool(bad))
