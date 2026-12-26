"""Fills the @@slots@@ of the page from the printed code (run/gateway.py) and reading_time.json, and writes the figures' data.
usage: python3 -B build_lesson.py js   prints window.GW = {...}     python3 -B build_lesson.py   stdin to stdout, slots filled"""
import html, json, pathlib, re, sys
S = pathlib.Path(__file__).resolve().parent; J = lambda n: json.loads((S / n).read_text()); e = lambda s: html.escape(str(s), quote=False)
if sys.argv[1:] == ["js"]:
    T, B, live, pr = J("run/long_try.json"), J("run/again/balance.json"), J("run/live.json"), J("run/price.json")
    def anew(who):
        known, out = {}, []
        for t, w in zip(T, who): out.append(t["in"] - known.get(w, 0)); known[w] = t["in"]
        return out
    draw = next(r for r in B["drawn at random"] if r["computed"] == 45086 and r["who"][17] != r["who"][18]); stay = B["the run stays where it began"][0]
    for r in (draw, stay): assert sum(anew(r["who"])) == r["computed"], (sum(anew(r["who"])), r["computed"])
    e3, C = J("run/again/e3.json")["cases"][0], J("run/again/provider_C.json")["sdk_default_t10"]; sends = [x["t"] for x in e3["events"]]
    at = [round(a - e3["t_start"], 1) for a, _, _ in C]; assert len(at) == 9
    # which question belongs to which try of the client? The gateway asks again after 5 s and a pause of 0.5 to 2 s; the chain that fits is the only one
    nine, left = [], at[:]
    for s, end in zip(sends, [sends[1], sends[2], e3["client_done_s"]]):
        q = [left.pop(0) if not nine else left.pop(left.index(min(left, key=lambda t: abs(t - s))))]
        for _ in range(2): c = [t for t in left if 5.4 < t - q[-1] < 7.3]; q.append(min(c, key=lambda t: abs(t - q[-1] - 6.2))); left.remove(q[-1])
        nine.append([round(s, 1), round(min(end, s + 10.1), 1), q])
    assert not left, left
    st = J("run/again/silent.json")["pieces arrive at, seconds"]
    print("// written by build_lesson.py from run/; do not edit\nwindow.GW=" + json.dumps({"draw": [draw["who"], anew(draw["who"])], "stay": [stay["who"], anew(stay["who"])], "nine": nine, "gone": round(e3["client_done_s"], 1), "stream": {k: v[1] for k, v in st.items()},
        "rest": {k: pr["given away from here to the end"][k] for k in ("Sonnet", "Haiku")}, "opus": pr["long try"]["ways"]["Opus alone"]["all"], "tape": [[t["fail"], t["miss"]] for t in T], "in": [t["in"] for t in T]}, separators=(",", ":")) + ";"); sys.exit()
G = (S / "run/gateway.py").read_text(); hl = lambda t: re.sub(r"(#[^\n]*)", r'<span class="c">\1</span>', e(t.strip("\n")))
def between(a, z): i = G.index(a); return G[i:G.index(z, i)]
rt = J("reading_time.json")
slot = {"READ": rt["read"], "ADV": rt["adv"], "ROUTES": hl(between("ROUTES = ", "TRIES")), "ANSWER": hl(between("TRIES = ", "\n\n") + "\n\n" + between("def answer", "class Gateway")), "GATEWAY": hl(G), "F6": (S / "f6_section.html").read_text().strip(), "OPSHEAD": (S / "ops_head.html").read_text().strip()}
def fill(m):
    if m[1] not in slot: sys.exit(f"no slot {m[1]}")
    return str(slot[m[1]])
sys.stdout.write(re.sub(r"@@([A-Z0-9]+)@@", fill, sys.stdin.read()))
