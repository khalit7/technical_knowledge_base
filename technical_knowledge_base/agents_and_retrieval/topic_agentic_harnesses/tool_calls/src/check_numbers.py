"""The numbers in the text against the kept runs; the printed code against the file that ran; the printed output against the kept output. usage: python3 -B src/check_numbers.py (exit 1 on a problem)"""
import html, json, pathlib, re, sys
S = pathlib.Path(__file__).resolve().parent; J = lambda n: json.loads((S / "runs" / n).read_text())
page = (S.parent / "index.html").read_text(); body = re.sub(r"<script.*?</script>|<style.*?</style>", " ", page, flags=re.S); T = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", "", body)))
rt, L, X, A, P = J("roundtrip.json"), J("out_loop.json"), J("out_test.json"), J("api.json"), J("out_practice.json"); bad = 0
def has(t, why):
    global bad
    if re.sub(r"\s+", " ", t) not in T: bad += 1; print("NOT ON THE PAGE", why, "|", t)
def eq(a, b, why):
    global bad
    if a != b: bad += 1; print("DIFFERS", why, a, b)
code = (S / "run/one_call.py").read_text(); has(code, "code"); has((S / "run/tools.json").read_text(), "tools.json"); has(rt["reply1"], "the call")
pres = "".join(html.unescape(x) for x in re.findall(r"<pre>(.*?)</pre>", body[body.index('id="tc-prompt"'):body.index("Complete and unchanged")], re.S))
eq(re.sub(r"\s+", "", pres), re.sub(r"\s+", "", rt["prompt1"]), "the whole prompt, spaces aside")
eq([rt["tokens1"], rt["tokens1_without_tools"], rt["tokens2"], rt["result_tokens"], len(rt["pieces1"])], [317, 44, 843, 481, 29], "tokens"); eq(rt["tokens1"] - rt["tokens1_without_tools"], 273, "cost of the tool")
eq([A["first"]["usage"]["prompt_tokens"], A["second"]["usage"]["prompt_tokens"]], [317, 843], "API prompts"); eq(rt["pieces1"][-1], "<|im_end|>", "end mark"); eq(rt["pieces1"][-2], "</tool_call>", "28th token")
f = X; print("test summary keys:", list(f)[:12])
flat = json.dumps(X)
for n in (156, 55, 119, 110, 229, 220, 186, 201, 12, 179, 24, 166, 163): eq(bool(re.search(rf"\b{n}\b", flat)), True, f"{n} in out_test.json")
for k in ("calls", "wrong name", "wrong arguments", "replies with a call"): has(f"{L[k]:,}", k)
eq([L["first replies with several calls"], L["later replies with several calls"], L["later replies with a call"], L["runs stopped at the limit"], L["limit of calls"], L["first replies that ask for README.md, then RULES.md"]], [133, 29, 3776, 55, 30, 98], "several calls, limit"); eq(L["wrong names"].get("search"), 1, "all but one of the wrong names list files")
for t in ("133 of the 230 first replies", "29 of the 3,776 later replies", "limit of 30 calls", "98 of the 133"): has(t, "several calls")
for k in ("form", "long", "trained"):
    g = X[k]; has(f"{g['good']}{100 * g['good'] / 230:.{1 if k == 'trained' else 0}f}%{int(100 * g['good_']['range'][0] + .5)} to {int(100 * g['good_']['range'][1] + .5)}%", "table row " + k)
for k in ("trained minus long", "long minus form"):
    d = X[k]; r = [int(abs(100 * v) + .5) * (1 if v >= 0 else -1) for v in d["range"]]; has(f"{int(100 * d['difference'] + .5)} points", k); has(f"{r[0]} to {r[1]}", k + " range")
eq(sum(int(k) * v for k, v in L["calls per reply"].items()), L["calls"] + 55, "calls per reply add up, with the 55 last calls at the limit"); eq(L["runs"], 230, "runs")
eq(L["calls"], L["carried out"] + L["wrong name"] + L["wrong arguments"] + L["right form, but the tool says error"], "calls add up")
print("problems", bad); sys.exit(bool(bad))
