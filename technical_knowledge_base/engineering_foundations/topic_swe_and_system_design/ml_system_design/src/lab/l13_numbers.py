"""Every number a reader sees in the Reading tab has a checked origin, or build.sh stops and leaves the page as it was.
1. TOKENS: written as @NAME@ in the text, filled by l13_data.py from the runs; its asserts check values against a second run or a sum.
2. CLAIMS: numbers typed in the text that follow from the code of the runs, data/prices.json, l13_calc.py or another page.
   Each is found by its sentence and compared.
3. SETUP: numbers typed in the text that nothing computes: settings, assumptions, sources, names, small counts.
4. l13_sentences.txt: every sentence that holds a number (in words too) or a token, as last read by a person. A changed number, or a token in
   another sentence's place, is a changed line and fails. After reading the difference: python3 -B lab/l13_numbers.py --accept
Run by build.sh: python3 -B lab/l13_numbers.py"""
import glob
import html
import json
import os
import re
import sys

import l13_calc as K
import l13_synth as S

HERE = os.path.dirname(os.path.abspath(__file__))
C, P, L6 = K.r, K.P, K.L6
T = json.load(open(os.path.join(HERE, "../out/l13.json")))["tokens"]
run = lambda n: json.load(open(os.path.join(HERE, "../runs", f"l13_{n}.json")))
B, G, O, F = run("fallback"), run("pasted"), run("offline"), run("flag")
usd = lambda v, d=0: f"${v:,.{d}f}"
n0 = lambda v: f"{round(v):,}"
so, ha = P["models"]["sonnet"], P["models"]["haiku"]
LOOK, MISS = O["look"], O["miss"]
bf, af = C["conv"]["before"], C["conv"]["after"]
day, tin, tout = L6["messages_per_day"], L6["tokens_in"], L6["tokens_out"]
rt = C["router"]
right = rt["to_small"] - rt["hard_to_small"]
one, two = f"{C['reply']['sonnet']:.5f}", f"{C['reply']['haiku']:.5f}"
APP = open(os.path.join(HERE, "l13_app.py")).read()
BRK = re.search(r"class Breaker:.*?threshold=(\d+), open_s=([\d.]+)", open(os.path.join(HERE, "../../../src/world/app/v3/chatapp/resilience.py")).read(), re.S)
DEADLINES = re.search(r"self\.main\.first_token\(\s*messages, max_tokens\), ([\d.]+)\)", APP).group(1), re.search(r"self\.second\.first_token\(\s*messages, max_tokens\), ([\d.]+)\)", APP).group(1)
assert DEADLINES[0] == DEADLINES[1], "the page gives both providers the same deadline"
FAILS, OPEN, WAIT = BRK.group(1), n0(float(BRK.group(2))), n0(float(DEADLINES[0]))
CUT = re.search(r"after_tokens tokens \(default (\d+)\)", open(os.path.join(HERE, "../../../src/world/model_stub/stub.py")).read()).group(1)
LINE = n0(100 * LOOK / MISS)
N = r"\$?(\d+(?:,\d{3})*(?:\.\d+)?)"
MORE = json.load(open(os.path.join(HERE, "../runs/l13_more.json")))
CLAIMS = [
    (rf"weeks without the bug \({N} data sets\)", (n0(len(MORE["quiet"])),)),
    (rf"The {N} data sets:", (n0(len(MORE["skew"])),)),
    (rf"above {N} / {N} = {N}%", (n0(LOOK), n0(MISS), LINE)),
    (rf"That is below {N}%: not flagged", (LINE,)),
    (rf"and a threshold, {N}%", (LINE,)),
    (rf"and a threshold \({N}%\)", (LINE,)),
    (rf"just below the line at {N}%", (LINE,)),
    (rf"goes on the first token: {N} seconds", (WAIT,)),
    (rf"wait at most {N} seconds for the first token", (WAIT,)),
    (rf"After {N} failures in a row the breaker opens: for {N} seconds it refuses", (FAILS, OPEN)),
    (rf"after {N} seconds, if the provider hangs", (WAIT,)),
    (rf"users wait {N} seconds first: those who", (WAIT,)),
    (rf"breaks off after {N} tokens", (CUT,)),
    (rf"by the token \({N} and {N} per million\)", (f"{ha['in']:.2f}", f"{ha['out']:.2f}")),
    (rf"Flag everybody @ 0 {N}", (n0(LOOK * 1000),)),
    (rf"chance × {N} > {N}, so flag", (n0(MISS), n0(LOOK))),
    (rf"Chance × {N} > {N}, so {N}%", (n0(MISS), "1", n0(100 / MISS))),
    (rf"At {N} a look that is {N}, paid once", (n0(LOOK), n0(LOOK * F["train_n"]))),
    (rf"about {N} minutes\. At {N} an hour that is {N}", ("4", "30", n0(30 * 4 / 60))),
    (rf"stands for {N} like it \({N}% is 1 in {N}\)", (n0(1 / O["loop"][0]["share"]), n0(100 * O["loop"][0]["share"]), n0(1 / O["loop"][0]["share"]))),
    (rf"and {N} in 10 of them need a person", (n0(10 * S.P["bug_needs"]),)),
    (rf"each for {N} seconds, while about {N} users a second", (n0(B["seconds"]), n0(B["rate"]))),
    (rf"message: {N} tokens in, {N} out\. Claude Sonnet 5\.6 costs {N} per million tokens in and {N} per million out", (n0(tin), n0(tout), n0(so["in"]), n0(so["out"]))),
    (rf"{N} × {N} / 1,000,000 \+ {N} × {N} / 1,000,000 = {N} \+ {N} = {N}",
     (n0(tin), n0(so["in"]), n0(tout), n0(so["out"]), f"{tin * so['in'] / 1e6:.5f}", f"{tout * so['out'] / 1e6:.5f}", one)),
    (rf"So take {N} as the least", (one,)),
    (rf"{N} rented GPUs at {N} an hour, enough for the busiest hour of an app with {N} million", (n0(L6["gpus"]), f"{K.G}", n0(day / 1e6))),
    (rf"Claude Sonnet 5\.6, by the token {N} {N} {N}", (one, n0(C["day"]["sonnet"]), f"{C['small']['sonnet']:.2f}")),
    (rf"a small model, by the token [^)]*\) {N} {N} {N}", (two, n0(C["day"]["haiku"]), f"{C['small']['haiku']:.2f}")),
    (rf"a small open model {N} {N} {N}", (f"{C['gpu_reply']:.5f}", n0(C["gpu_day"]), f"{C['small']['gpu']:.2f}")),
    (rf"{N} / {N} is that many Haiku replies", (f"{C['small']['gpu']:.2f}", two)),
    # "your own GPUs are cheaper" at 10 million a day: asserted below
    (rf"At {N} a day the app still rents two GPUs, one of them as a spare, and pays {N} for {N} worth", (n0(C["small"]["messages"]), f"{C['small']['gpu']:.2f}", f"{C['small']['haiku']:.2f}")),
    (rf"Twelve short lines make {N} tokens", (T["PA_L"],)),
    (rf"allows {N} requests, {N} million tokens in and {N} million tokens out a minute", (n0(P["limits"]["rpm"]), n0(P["limits"]["itpm"] / 1e6), n0(P["limits"]["otpm"] / 1e6))),
    (rf"busiest hour has {N} messages a second", (n0(L6["peak_per_s"]),)),
    (rf"stops at {N} a month, less than six days at {N}\.", (n0(P["limits"]["usd_per_month"]), n0(C["day"]["sonnet"]))),
    (rf"Yes: {N} × {N} × 24 hours, divided by {N} million messages, is {N}\.", (n0(L6["gpus"]), f"{K.G}", n0(day / 1e6), f"{C['gpu_reply']:.6f}")),
    (rf"costs {N} per million, not {N}: a twentieth", (f"{so['read']:.2f}", n0(so["in"]))),
    (rf"a little more than usual, {N}\.", (f"{so['write5m']:.2f}",)),
    (rf"Turn 1\. {N} tokens in: the instructions with the time on top, then the user's {N} tokens", (n0(bf[0]["in"]), "130")),
    (rf"so all {N} tokens are read again", (n0(bf[1]["in"]),)),
    (rf"Turn 3\. {N} tokens, all in full\. Turn 4\. {N} tokens\. Turn 5\. {N} tokens\.", tuple(n0(x["in"]) for x in bf[2:])),
    (rf"The same {N} tokens, with the time", (n0(af[0]["in"]),)),
    (rf"The first {N} tokens match and cost a twentieth\. New are {N}: the last reply \({N}\) and the new message \({N}\)", (n0(af[1]["cached"]), n0(af[1]["new"]), n0(K.TOUT), "130")),
    (rf"Turn 3\. {N} match, {N} are new\. Turn 4\. {N} match, {N} are new\. Turn 5\. {N} match", (n0(af[2]["cached"]), n0(af[2]["new"]), n0(af[3]["cached"]), n0(af[3]["new"]), n0(af[4]["cached"]))),
    (rf"Why {N}% and not more", (T["CV_S"],)),
    (rf"section 6's limit of {N} million tokens in", (n0(P["limits"]["itpm"] / 1e6),)),
    (rf"Say {N}% of messages are easy", (n0(100 * rt["easy"]),)),
    (rf"the small model gets {N}% of all messages, {N}% rightly and {N}% wrongly\. Each costs {N}% less", (n0(100 * rt["to_small"]), n0(100 * right), n0(100 * rt["hard_to_small"]), n0(100 * (1 - C["reply"]["haiku"] / C["reply"]["sonnet"])))),
    (rf"But the {N}% are hard questions", (n0(100 * rt["hard_to_small"]),)),
    (rf"one answer would cost {N}, ten times", (f"{10 * C['reply']['sonnet']:.3f}",)),
    (rf"{N} a reply; a limit of tokens per user", (one,)),
    (rf"{N} messages a second for {N} s, {N} tokens a reply", (n0(B["rate"]), n0(B["seconds"]), n0(B["max_tokens"]))),
]
OTHER = [("../../../capacity_planning_and_performance/index.html", (r"\$0\.000101", r"\b222\b")),                       # lesson 6
         ("../../../../../systems_and_performance/topic_inference_and_serving/batching_kv_cache_and_scheduling/index.html", (r"15\.5", r"142\.2", r"2,048"))]
SETUP = {
    "sections, lessons, core ideas, small counts, list numbers": "0 1 2 3 4 5 6 7 8 9 10 11 12 13 14",
    "costs we assume, the threshold, the example of a chance": "$2 $10 $1 $1,000 1,000 20% 30% 30 100 40% $30",
    "settings of the runs": "16 17.6 2,000 20 500 64 50 2% 512 256",
    "names and versions": "5.6 5.5 2.5 5090", "dates, a time of day, rule numbers of Google's list": "2026 22 18 2024 14 03 29 31 34 45 1%",
    "suggestions and assumptions": "5% 60% 130 10,000 100,000", "statuses of an HTTP answer": "400 401 402 403 404 408 422 429", "quoted from another page, see OTHER": "$0.000101 15.5 142.2 2,048",
}
text = ""
for f in sorted(glob.glob(os.path.join(HERE, "../parts/20_read_*.html"))):
    s = re.sub(r"<style.*?</style>|<code>.*?</code>|<pre.*?</pre>", " ", open(f).read(), flags=re.S)
    s = re.sub(r"\{\{([^|{}]+)\|[^{}]+\}\}", r"\1", re.sub(r"@[A-Z][A-Z0-9_]*@", "@", s))
    text += html.unescape(re.sub(r"<[^>]+>", " ", s)) + " "
text = re.sub(r"\s+([.,;:])", r"\1", re.sub(r"\s+", " ", text)).replace("$@", "@")
assert C["gpu_day"] < C["day"]["haiku"]
bad, seen = [], [False] * len(text)
for rx, want in CLAIMS:
    m = re.search(rx, text)
    if not m:
        bad.append(("sentence not found", rx[:90].replace(N, "N")))
        continue
    if m.groups() != tuple(want):
        bad.append((m.group()[:120], "expected", want))
    for hit in re.finditer(rx, text):
        seen[hit.start():hit.end()] = [True] * (hit.end() - hit.start())
allowed = {v for vs in SETUP.values() for v in vs.split()} | {n0(F["live_n"])}
js = open(os.path.join(HERE, "../parts/29_js_l13_figs.js")).read()
caps = " ".join(re.findall(r"'((?:[^'\\\n{}=;<>]|\\.)*[a-z] (?:[^'\\\n{}=;<>]|\\.)*[.?])'", js))
typed = 0
for where, t in (("text", text), ("figure", caps)):
    for m in re.finditer(r"\$?\d[\d,]*(?:\.\d+)?%?", t):
        v, typed = m.group().rstrip(","), typed + 1
        if not (where == "text" and seen[m.start()]) and v not in allowed:
            bad.append((where, v, t[max(0, m.start() - 40): m.end() + 25]))
page = lambda p: html.unescape(re.sub(r"<[^>]+>", " ", open(os.path.join(HERE, p), errors="ignore").read()))
for p, rxs in OTHER:
    if not os.path.exists(os.path.join(HERE, p)):
        bad.append(("page not found", p))
        continue
    bad += [("not on the other page", p, r) for r in rxs if not re.search(r, page(p))]
# numbers written as words ("one" is too common to count)
WORDS = r"\b(two|three|four|five|six|seven|eight|nine|ten|twelve|twenty|hundred|thousand|half|third|quarters?|fifth|tenth|tenfold|twentieth|twice|doubled?|\w+ times)\b"
marked = ""
for f in sorted(glob.glob(os.path.join(HERE, "../parts/20_read_*.html"))):
    s = re.sub(r"<style.*?</style>|<pre.*?</pre>", " ", open(f).read(), flags=re.S)
    marked += html.unescape(re.sub(r"<[^>]+>", " ", re.sub(r"\{\{([^|{}]+)\|[^{}]+\}\}", r"\1", s))) + " "
now = [x for t in (marked, caps) for x in re.split(r"(?<=[.?!:]) ", re.sub(r"\s+", " ", t).strip()) if re.search(r"\d|@[A-Z]|" + WORDS, x, re.I)]
LOCK = os.path.join(HERE, "l13_sentences.txt")
if "--accept" in sys.argv:
    open(LOCK, "w").write("\n".join(now) + "\n")
read = open(LOCK).read().splitlines() if os.path.exists(LOCK) else []
bad += [("sentence not read yet", x) for x in now if x not in read] + [("sentence gone or changed", x) for x in read if x not in now]
for b in bad:
    print("NUMBER", *b)
print(f"numbers: {typed} typed, {len(CLAIMS)} claims computed, {len(bad)} problems")
sys.exit(bool(bad))
