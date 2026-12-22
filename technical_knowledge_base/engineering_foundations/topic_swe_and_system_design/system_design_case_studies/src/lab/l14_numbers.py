"""Every number a reader sees in the Reading tab has a checked origin, or build.sh stops and leaves the page as it was.
1. TOKENS: written as @NAME@ in the text, filled by l14_data.py from the runs; its asserts hold what the text says in words.
2. CLAIMS: numbers typed in the text that follow from the estimate's assumptions, the code of the runs or a sum. Each is found by its sentence.
3. SETUP: numbers typed in the text that nothing computes: settings, assumptions, sources, names, small counts.
4. l14_sentences.txt: every sentence that holds a number (in words too) or a token, as last read by a person. A changed number, or a token in
   another sentence's place, is a changed line and fails. After reading the difference: python3 -B lab/l14_numbers.py --accept
Run by build.sh: python3 -B lab/l14_numbers.py"""
import glob
import html
import json
import math
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
T = json.load(open(os.path.join(HERE, "../out/l14.json")))["tokens"]
run = lambda n: json.load(open(os.path.join(HERE, "../runs", f"l14_{n}.json")))
K, L, S, F, SRC = run("links"), run("limiter"), run("seats"), run("feed"), open(os.path.join(HERE, "l14_links.py")).read()
n0 = lambda v: f"{round(v):,}"
N = r"\$?(\d+(?:,\d{3})*(?:\.\d+)?)"

# the estimate of section 2, from its assumptions
MSG, CARRY, CLICKS, PEAK, BYTES, YEARS, USERS, FIRST = 10_000_000, 0.1, 10, 2, 500, 5, 1_000_000, 0.1
links = MSG * CARRY
avg = links * CLICKS / 86400
busy = round(avg) * PEAK
stored = links * 365 * YEARS
tb = stored * BYTES / 1e12
burst = USERS * FIRST / 60
LEN = int(re.search(r"for _ in range\((\d+)\)", SRC).group(1))
six, seven = 62 ** 6, 62 ** 7
odds = lambda codes: round(codes / stored) if codes / stored < 100 else round(codes / stored, -1)
assert LEN == 7 and round(busy) == K["busy_rate"] and round(burst) == K["announce_rate"]
BTB, COPY = 600e6 * 12 * YEARS * BYTES / 1e12, 500                                  # MB a second: lesson 10
bitly = 6e9 / (30 * 86400) * PEAK
READS, POSTS, FOL = 300_000, 5_000, 75                                           # High Scalability 2013: world/published.json
CLOCK, CLOSE = [5, 5, 3, 3, 9, 12, 8], 3                                                   # the drill's clock
drill = open(os.path.join(HERE, "../parts/31_js_drill.js")).read()
assert [int(x) for x in re.findall(r"',(\d+)\]", re.search(r"const STEPS=(.*?);", drill).group(1))] == CLOCK
CLAIMS = [
    (rf"{N} million new links a day, {N} a second", (n0(links / 1e6), n0(links / 86400))),
    (rf"Assume {N} clicks for each link: {N} million a day\. A day has {N} seconds, so {N} a second", (n0(CLICKS), n0(links * CLICKS / 1e6), "86,400", n0(avg))),
    (rf"on a real service\): {N} clicks a second", (n0(busy),)),
    (rf"Assume {N} bytes a link\. {N} million × 365 days × {N} years × {N} bytes is about {N} TB", (n0(BYTES), n0(links / 1e6), n0(YEARS), n0(BYTES), f"{tb:.1f}")),
    (rf"in the first minute: {N} / 60 = {N} clicks a second", (n0(USERS * FIRST), n0(burst))),
    (rf"make 62 6, about {N} billion codes; seven make {N} trillion\. In five years we store {N} billion links\. With six, 1 in {N} codes", (n0(six / 1e9), f"{seven / 1e12:.1f}", f"{stored / 1e9:.1f}", n0(odds(six)))),
    (rf"With seven it is 1 in {N}\.", (n0(odds(seven)),)),
    (rf"Are {N} clicks a second a lot", (n0(busy),)),
    (rf"62 6 = {N} billion, divided by {N} billion links is {N}\. 62 7 = {N} trillion, divided by the same is {N}", (f"{six / 1e9:.1f}", f"{stored / 1e9:.3f}", n0(odds(six)), f"{seven / 1e12:.2f}", n0(odds(seven)))),
    (rf"So far: {N} clicks a second at a busy hour, {N} on one link", (n0(busy), n0(burst))),
    (rf"At {N} billion stored links, 1 insert in {N} has to draw again", (f"{stored / 1e9:.1f}", n0(odds(seven)))),
    (rf"First the busy hour: {N} a second, spread over {N} links\. Then the announcement: {N} a second on one link, on top of the {N} on the others\.",
     (n0(busy), "100,000", n0(burst), n0(busy))),
    (r"clicks a second, not " + N, (n0(burst),)),
    (rf"The line for the row grows by {N} - @ = @ clicks a second", (n0(burst),)),
    (rf"Section 2 will find {N} clicks a second in the ordinary busy hour, fine for one copy, and {N} a second on one link", (n0(busy), n0(burst))),
    (rf"There is room left: {N} clicks a second", (n0(busy + burst),)),
    (rf"test database's memory \({N} GB\)", (n0(F["stack"]["containers"]["pg"]["mem_mib"] / 1024),)),
    (rf"plus the {N} requests a second of this script", (n0(10_000 / 60),)),
    (rf"a smaller company: {N} people, who each follow {N} as well", (n0(F["users"]), n0(F["follows_each"]))),
    (rf"about {N} clicks \(\({N} - @\) × {N}\) still wait at the end of the minute, and the count runs about two minutes late", (n0(round(60 * (K["announce_rate"] - int(T["RATE"])), -3)), n0(burst), "60")),
    (rf"every row in memory: {N} million links, one day's worth, @ MB\. Our own {N} TB", (n0(links / 1e6), f"{tb:.1f}")),
    (rf"written together: {N} clicks on one link", (n0(burst),)),
    (rf"Ours, busy hour {N} {N} TB", (n0(busy), f"{tb:.1f}")),
    (rf"Ours, announcement {N} {N} TB", (n0(busy + burst), f"{tb:.1f}")),
    (rf"{N} times ours \(Bitly, 2014\), busy hour {N} {N} TB", (n0(bitly / busy), n0(round(bitly, -1)), n0(BTB))),
    (rf"{N} times ours, announcement {N} {N} TB", (n0(bitly / busy), n0(round(bitly, -1) + round(bitly / busy) * USERS * FIRST / 60), n0(BTB))),
    (rf"can still store {N} TB, but filling a new replica with it takes {N} hours at {N} MB a second \({N} TB: half an hour\)", (n0(BTB), n0(BTB * 1e6 / COPY / 3600), n0(COPY), f"{tb:.1f}")),
    (rf"web address \(, at most {N} characters\)", ("2,083",)),
    (rf"with {N} requests a minute, gets {N} changes a second", ("10,000", n0(10_000 / 60))),
    (rf"changed a quiet row {N} times", (n0(K["runs"]["v1_announce"][0]["one_change_ms"]["n"]),)),
    (rf"as they have their answer, {N} seconds", (n0(run("max")["seconds"]),)),
    (rf"Assume that its {N} million people open a feed {N} times a day: {N} a second", (n0(USERS / 1e6), "10", n0(round(USERS * 10 / 86400) * PEAK))),
    (rf"we rounded {N} posts up to {N}\. The {N} comes from the same two figures \({N} billion divided by {N} million\)", (n0(round(400e6 / 86400, -1)), n0(POSTS), n0(30e9 / 400e6), "30", "400")),
    (rf"reads one list: {N} reads more\. Together that is {N} times fewer steps", (n0(READS), n0(READS * FOL / (POSTS * FOL + READS)))),
    (rf"Our {N}, {N}, {N} and {N} minutes lie", (n0(sum(CLOCK[:2])), n0(sum(CLOCK[2:5])), n0(sum(CLOCK[5:]) - CLOSE), n0(CLOSE))),
    (rf"up to {N} × 100\.", (n0(L["copies"]),)),
    (rf"Four copies got {N} requests for one user at the same moment, with a limit of {N}\.", (n0(L["requests"]), n0(L["limit"]))),
    (rf"{N} × {N} = {N} million look-ups a second", (n0(READS), n0(FOL), f"{READS * FOL / 1e6:.1f}")),
    (rf"copied into {N} lists: {N} × {N} = {N} writes a second", (n0(FOL), n0(POSTS), n0(FOL), n0(POSTS * FOL))),
    (rf"{N} to {N}, or {N} to 1", (n0(READS), n0(POSTS), n0(READS / POSTS))),
    (rf"a second of clicks is about {N}, so", (n0(round(busy + burst, -2)),)),
    (rf"\({N}, {N} and {N} seconds after the start\)", ("6.0", "6.3", "6.6")),
    (rf"Lesson 5's {N} a second were reads that we had made slower, with {N} ms of extra work", ("228", "4")),
    (rf"{N} billion deliveries a day, which is {N} a second, from {N} million posts a day, {N} a second", ("30", n0(round(30e9 / 86400, -3)), "400", n0(round(400e6 / 86400, -1)))),
    (rf"For each of the {N} seats, {N} people ask", (n0(S["seats"]), n0(S["people"]))),
    (rf"Minutes 0 to {N}: requirements", (n0(CLOCK[0]),)),
    (rf"{N} to {N}: the estimate", (n0(CLOCK[0]), n0(sum(CLOCK[:2])))),
    (rf"{N} to {N}: interface and data", (n0(sum(CLOCK[:2])), n0(sum(CLOCK[:4])))),
    (rf"{N} to {N}: the simplest design", (n0(sum(CLOCK[:4])), n0(sum(CLOCK[:5])))),
    (rf"{N} to {N}: what breaks first", (n0(sum(CLOCK[:5])), n0(sum(CLOCK) - CLOSE))),
    (rf"{N} to {N}: close", (n0(sum(CLOCK) - CLOSE), n0(sum(CLOCK)))),
    (rf"inside those ranges and add up to {N}\.", (n0(sum(CLOCK)),)),
    (rf"Link shortener A few clicks may be missed, a second late {N} clicks", (n0(burst),)),
    (rf"he busy hour \({N} clicks a second\) and the worst minute \({N} on one link\)", (n0(busy), n0(burst))),
]
OTHER = [("../../../partitions_clocks_and_consensus/index.html", (r"at 500 MB a second",)),
         ("../../../latency_and_queueing/index.html", (r"227\.7", r"4 ms of busy Python")),
         ("../../../capacity_planning_and_performance/index.html", (r"3,893 reads a second", r"1\.92", r"10 million messages a day", r"1 million people a day"))]        # lesson 6
SETUP = {
    "sections, lessons, small counts, list numbers, the example of the limiter and the seat": "0 1 2 3 4 5 6 7 8 9 10 11 12 13 14 97 98 99 101 137",
    "assumptions": "500 50 10,000 100 20 200 1,000 60 365 90 100,000 70% 64 32", "status codes": "201 301 302 404 422 429",
    "from sources": "2014 2012 2013 2022 2023 2026 31 6 600 3.5 45 1.92 15 25 3 30 11 19 800 75 5,000 300,000", "versions, names, times of day in the example": "17.6 7.4 16 14:05 14:05:59 14:06:00 05 06 00 59",
    "figure captions repeat": "375,000 22.5 232 1,667 116 0.9 62",
}
text = ""
for f in sorted(glob.glob(os.path.join(HERE, "../parts/20_read_*.html"))):
    s = re.sub(r"<style.*?</style>|<code>.*?</code>|<pre.*?</pre>", " ", open(f).read(), flags=re.S)
    s = re.sub(r"\{\{([^|{}]+)\|[^{}]+\}\}", r"\1", re.sub(r"@[A-Z][A-Z0-9_]*@", "@", s))
    text += html.unescape(re.sub(r"<[^>]+>", " ", s)) + " "
text = re.sub(r"\s+([.,;:])", r"\1", re.sub(r"\s+", " ", text)).replace("$@", "@")
assert 110 < 60 * (K["announce_rate"] - int(T["RATE"])) / int(T["RATE"]) < 135                                    # "about two minutes"
assert "asyncio.sleep(6 + 0.3 * rep)" in open(os.path.join(HERE, "l14_runs.py")).read()
assert max(F["sizes"], key=int) == "1000000" and 100 * F["sizes"]["1000000"]["posts_bytes"] > 3 * F["stack"]["containers"]["pg"]["mem_mib"] * 2**20   # a hundred times the posts do not fit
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
allowed = {v for vs in SETUP.values() for v in vs.split()}
js = open(os.path.join(HERE, "../parts/29_js_l14_figs.js")).read()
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
LOCK = os.path.join(HERE, "l14_sentences.txt")
if "--accept" in sys.argv:
    open(LOCK, "w").write("\n".join(now) + "\n")
read = open(LOCK).read().splitlines() if os.path.exists(LOCK) else []
bad += [("sentence not read yet", x) for x in now if x not in read] + [("sentence gone or changed", x) for x in read if x not in now]
for b in bad:
    print("NUMBER", *b)
print(f"numbers: {typed} typed, {len(CLAIMS)} claims computed, {len(bad)} problems")
sys.exit(bool(bad))
