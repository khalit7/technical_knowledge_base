"""The numbers in the lesson's text against runs6/facts6.json and the arithmetic they are made of. usage: python3 -B src/check_numbers.py (exit 1 on a problem)"""
import html, json, pathlib, re, sys
S = pathlib.Path(__file__).resolve().parent; F = json.loads((S / "runs6/facts6.json").read_text())
page = (S.parent / "index.html").read_text(); page = page[page.index('id="t-read"'):]; body = re.sub(r"<script.*?</script>|<style.*?</style>", " ", page, flags=re.S); T = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", "", re.sub(r"</t[dhr]>", " ", body)))); bad = 0
def has(t, why):
    global bad
    t = f"{t:,}" if isinstance(t, int) else t
    if not re.search(r"(?<![\d,.])" + re.escape(re.sub(r"\s+", " ", t)) + r"(?![\d]|,\d)", T): bad += 1; print("NOT ON THE PAGE", why, "|", t)
def eq(a, b, why):
    global bad
    if a != b: bad += 1; print("DIFFERS", why, a, b)
R, K = F["records"], F["kept"]; t = R["total"]
five, hour, two = K["five-cents_1"]["replies"], K["hour-totals_1"]["replies"], K["written-twice_1"]["replies"]
for a in five: has(a["read"], "smallest task")
has(sum(a["read"] for a in five), "smallest task, sum"); eq([a["cached"] for a in five], [0, 576, 1152, 1152], "cached"); eq([a["read"] - a["cached"] for a in five], [595, 545, 65, 139], "computed"); eq(five[-1]["read"] + five[-1]["out"], 1314, "largest"); eq([five[-1]["front"], five[-1]["own"], five[-1]["res"]], [476 + 83 + 36, 147, 549], "parts")
s = sum(a["read"] for a in hour); c = sum(a["cached"] for a in hour); has(s, "long try"); has(c, "long, cached"); has(s - c, "long, computed"); has(hour[-1]["read"], "last window"); g = K["hour-totals_1"]["grew"][16]; has(g, "journal"); eq(g, max(K["hour-totals_1"]["grew"]), "the largest result"); has(g * 13, "journal read 13 times"); eq(len(hour), 30, "replies"); eq(round(s / hour[-1]["read"], 1), 14.6, "15 times")
has(sum(a["out"] for a in hour), "written"); has(s - hour[-1]["read"], "cached at best")
eq([round(s * 4e-6, 2), round(hour[-1]["read"] * 5e-6, 2), round((s - hour[-1]["read"]) * .2e-6, 2), round(hour[-1]["read"] * 5e-6 + (s - hour[-1]["read"]) * .2e-6, 2), round(sum(a["out"] for a in hour) * 20e-6, 2)], [1.32, .11, .06, .17, .05], "dollars")
for a in two: has(a["read"], "written-twice")
e = t["read"]; has(e, "all read"); has(t["cached"], "all cached"); has(e - t["cached"], "all computed"); has(t["out"], "all written"); eq(round(t["cached"] / e, 2), .90, "90%"); [has(t[k], k) for k in ("front", "own", "res")]; eq([round(100 * t[k] / e) for k in ("front", "own", "res")], [10, 26, 64], "shares read")
has(R["replies"], "replies"); [has(x, "rule") for x in R["rule"]]; eq(R["slope"], 1.769, "slope"); eq(round(2 ** 1.769, 1), 3.4, "twice as many")
m = {b["lo"]: b["median"] for b in R["by_replies"]}; has(int(m[6]), "6 to 10"); has(int(m[16]), "16 to 20"); has(round(m[26] + .01), "26 to 31")
f = R["full"]; eq([sum(a["why"] == "window full" for a in f), len(f), sum(a["passed"] for a in f), sum(a["results_20000"] > 0 for a in f), sum(a["replies"] == 2 for a in f)], [12, 15, 2, 15, 4], "full windows")
eq([600 * 10 + 500 * 45, 600 * 20 + 500 * 190], [28500, 107000], "formula"); eq([round(1.25 + .9, 2), round(1.25 + .45, 2)], [2.15, 1.7], "check yourself")
for name in ("runs",):
    p = S / "check_runs.py"
    if p.exists(): exec(p.read_text())
print("problems", bad); sys.exit(bool(bad))
