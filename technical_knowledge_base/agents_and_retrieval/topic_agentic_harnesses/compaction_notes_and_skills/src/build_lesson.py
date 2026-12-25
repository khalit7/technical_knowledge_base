"""Fills the @@slots@@ of the page from the kept runs (runs/*.json, runs/long.py) and reading_time.json.
usage: python3 -B build_lesson.py js   prints window.CM = {...}     python3 -B build_lesson.py   stdin to stdout, slots filled"""
import html, json, pathlib, re, sys
S = pathlib.Path(__file__).resolve().parent; J = lambda n: json.loads((S / "runs" / n).read_text())
T, X = J("out_test.json"), J("example.json"); W = X["ways"]; A = T["all"]
e = lambda s: html.escape(s, quote=False); n = lambda x: f"{x:,.0f}"; half = lambda x: int(abs(x) + .5) * (1 if x >= 0 else -1)
def blocks(items):
    """One block for each call together with its result."""
    out, i = [], 0; word = {"read_file": "read", "run_command": "run", "edit_file": "edit", "list_files": "list_files", "note": "note"}
    while i < len(items):
        m = items[i]
        if m["n"].startswith("model: ") and i + 1 < len(items) and items[i + 1]["k"] == "result":
            j = i + 1; t = m["t"]; r = 0; gone = False
            while j < len(items) and items[j]["k"] == "result": r += items[j]["t"]; gone |= items[j]["gone"]; j += 1
            a, _, b = m["n"][7:].partition(" "); out.append(dict(k="gone" if gone else "result" if r >= t else "model", t=t + r, n=(word.get(a, a) + " " + b.replace("python3 -m ", "").replace(" + read_file ", " + ").replace(" 2>&1", "")).strip())); i = j
        else: out.append(dict(k=m["k"], t=m["t"], n=m["n"])); i += 1
    return out
C = W["compact"]; R0 = {w: W[w]["rooms"][0] for w in W if W[w]["rooms"]}
RT = json.loads((S / "reading_time.json").read_text())
INV = """...F.
FAIL: test_no_unit_twice (tests.test_offers.TestOffers)
...
Ran 5 tests in 0.001s

FAILED (failures=1)"""
ROWS = [("nothing", "nothing done", "the try ends at 8,000 tokens"), ("drop", "old results left out", ""), ("compact", "compaction", "a summary"), ("notes", "notes", "NOTES.md"), ("fresh", "fresh start", "with a list of the changes"), ("large", "for comparison: large window", "32,768 tokens")]
if sys.argv[1:] == ["js"]:
    saw = []
    for w, name in (("large", "large window"), ("drop", "old results left out"), ("compact", "compaction"), ("fresh", "fresh start")):
        st = X["base_steps"] if w == "large" else W[w]["steps"]; v, cut, room = [], [], False
        for s in st:
            if s["kind"] == "room": room = True
            elif s["kind"] == "model" and s["what"] != "summary":
                if room: cut.append(len(v)); room = False
                v.append(s["tokens_in"] + s["tokens_out"])
        d = X["base"] if w == "large" else W[w]; end = {"finished": "finished", "too many calls": "stopped at 30 calls", "window full": "window full"}[d["why"]]
        if w != "large": saw.append(dict(n=name, v=v, cut=cut, ok=d["passed"], e=("solved" if d["passed"] else "not solved") + ", " + end))
    c0 = C["rooms"][0]; put = next(i for i in c0["items"] if i["n"] == "the summary")
    D = dict(before=blocks(X["before"]), beforeTokens=X["before_tokens"], keep=1, after={w: blocks(R0[w]["items"]) for w in R0}, afterTokens={w: R0[w]["after"] for w in R0}, notesBefore=blocks(X["notes_before"]) if "notes" in R0 else [], notesBeforeTokens=R0["notes"]["before"] if "notes" in R0 else 0,
             reqTokens=C["summary_calls"][0]["tokens_in"], sumTokens=C["summary_calls"][0]["tokens_out"], putTokens=put["t"], sumName="the summary", askTokens=X["ask_tokens"], saw=saw, shared=X["shared_replies"],
             res=[dict(n=nm, d=d, v=A[k]["passed"], max=T["tries"], t=str(A[k]["passed"]), b=k != "large", c="var(--mute)" if k in ("nothing", "large") else "var(--c1)") for k, nm, d in ROWS if k in A])
    print("// written by build_lesson.py from runs/; do not edit\nwindow.CM=" + json.dumps(D).replace("</", "<\\/") + ";"); sys.exit()
def say(cls, k, t): return f'<div class="cm-say{cls}"><span class="k">{k}</span><pre>{t}</pre></div>'
def steps(st, a, b, cut=260):
    """The messages of a stretch of a try, as they are in the record."""
    out = ""
    for s in st[a:b]:
        if s["kind"] == "model": out += say("", "the model writes", e(s["text"].strip()[:cut]) + (" ..." if len(s["text"].strip()) > cut else ""))
        elif s["kind"] == "tool": out += say(" r", "the program answers", e(s["result"].strip()[:cut]) + (" ..." if len(s["result"].strip()) > cut else ""))
    return out
def RESULTS():
    """The tables, and the sentences whose numbers come from the runs."""
    again = J("out_again.json")["solved_of_230"]; two = {"nothing": again["nothing 2"], "compact": again["compaction 2"]}
    res = "".join(row(nm + (f" ({d})" if d else ""), A[k]["passed"], two.get(k, "&ndash;"), mil(A[k]["tokens_in_all"]), on=k == "compact") for k, nm, d in ROWS if k in A)
    when = row("never; the try ends at 8,000", A["nothing"]["passed"], 0, mil(A["nothing"]["tokens_in_all"])) + row("at 6,000 tokens", A["compact"]["passed"], T["summaries"]["compact"]["written"], mil(A["compact"]["tokens_in_all"]), on=True) + row("at 4,000 tokens", A["early"]["passed"], T["summaries"]["early"]["written"], mil(A["early"]["tokens_in_all"]))
    d = cmp("early", "compact"); q = T.get("rules"); r = [half(x) for x in q["range"]] if q else None
    out = dict(RESROWS=res, WHENROWS=when, EARLYDIFF=-d[0], EARLYPTS=f"{-d[1]} points, range {-d[3]} to {-d[2]}")
    L = (S / "runs/long.py").read_text(); txt = lambda name, end='"': (re.search(rf'^{name} = """(.*?)"""$', L, re.M | re.S) or re.search(rf'^{name} = "(.*)"$', L, re.M))[1].encode().decode("unicode_escape").strip()
    out["TEXTS"] = "".join(say(" u", t, e(txt(k))) for k, t in (("ASK_SUMMARY", "the request for a summary (at most 1,000 tokens)"), ("AFTER_SUMMARY", "the message that takes the place of the old ones"), ("ABOUT_NOTES", "notes: added to the standing text"), ("REMIND", "notes: the reminder, above 4,000 tokens, if nothing was noted since the last deletion"), ("AFTER_NOTES", "notes: the message after the deletion"), ("FRESH", "fresh start: added to the task"), ("GONE", "in the place of an old result")))
    B = T["branched"]; w = lambda k, y: B[k]["why"].get(y, 0); ag = T["again"]
    out["BRANCHROWS"] = "".join(row(nm, B[k]["passed"], w(k, "finished") + w(k, "cut off"), w(k, "too many calls"), w(k, "window full"), ag[k]["tries"] if k in ag else "") for k, nm, _ in ROWS if k in B)
    names = {"nothing": "nothing done", "large": "large window", "early": "compaction at 4,000", **{k: nm for k, nm, _ in ROWS if k not in ("nothing", "large")}}
    out["DIFFROWS"] = "".join(row(" against ".join(names[x] for x in k.split(" minus ")), f"{v['tries']:+d}".replace("-", "&minus;"), f"{v['points']:+.1f}".replace("-", "&minus;"), f"{v['range'][0]:.1f} to {v['range'][1]:.1f}".replace("-", "&minus;")) for k, v in D.items())
    def diff(a, b, sign=True): t, _, lo, hi = cmp(a, b); return f"{abs(t)}", f"{lo} to {hi} points".replace("-", "&minus;")
    def said(a, b): t, r = diff(a, b); return f"{t} tries fewer, range {r}" if cmp(a, b)[0] < 0 else f"{t}, range {r}"
    out.update(D_COMPACT=diff("compact", "nothing")[0], D_COMPACTLARGE=said("compact", "large"), D_DROP=diff("drop", "nothing")[0], D_NOTES=diff("notes", "nothing")[0], D_FRESH=diff("fresh", "nothing")[0])
    out["RANGES"] = ", ".join(f"{nm} {diff(k, 'nothing')[1].replace(' points', '')}" for k, nm in (("compact", "compaction"), ("drop", "old results left out"), ("notes", "notes"), ("fresh", "fresh start")))
    G = J("out_again.json"); Pr = G["pairs"]; pr = lambda p: f"{100 * p:.1f}"; nm = {"nothing 1": "nothing done, first batch", "nothing 2": "nothing done, second batch", "compaction 1": "compaction, first batch", "compaction 2": "compaction, second batch", "compaction early": "compaction at 4,000 (one batch)"}
    out["AGAINROWS"] = "".join(row(" against ".join(nm[x] for x in k.split(" against ")), v["only_first"], v["only_second"], f"{v['gap']:+d}".replace("-", "&minus;"), pr(v["p_tasks"]) + "%", on=k == "compaction 2 against nothing 2") for k, v in Pr.items())
    out.update(NOTHING2=G["solved_of_230"]["nothing 2"], COMPACT2=G["solved_of_230"]["compaction 2"], NEWNOTHING=mil(A["nothing"]["tokens_new_all"]), NEWCOMPACT=mil(A["compact"]["tokens_new_all"]), NEWEARLY=mil(A["early"]["tokens_new_all"]))
    for i, k in ((1, "compaction 1 against nothing 1"), (2, "compaction 2 against nothing 2"), (3, "compaction 1 against compaction early")): out.update({f"A{i}UP": Pr[k]["only_first"], f"A{i}DOWN": Pr[k]["only_second"], f"A{i}P": pr(Pr[k]["p_tasks"])})
    F = J("out_after_false.json")["reports a change"]; out.update(FRESHLIMIT=J("out_test.json")["branched"]["fresh"]["why"]["too many calls"], COMPLIMIT=J("out_test.json")["branched"]["compact"]["why"]["too many calls"], FALSESAID=F["says_it_is_missing"], FALSEEDIT=F["edited_after"], FALSESOLVED=F["solved"], FALSENOTHING=F["nothing_solved"])
    t = q["inside"] - q["named"]; out.update(INSIDE=q["inside"], RULESDIFF=f"{abs(t)} {'fewer' if t < 0 else 'more'} than before", RULESRANGE=f"{r[0]} to {r[1]} points".replace("-", "&minus;"))
    if q: out.update(OPENEDNAMED=q["opened_named"], NOTOPENED=q["tries"] - q["opened_named"], RULESTAB='<div class="tw"><table class="cm-t"><thead><tr><th>RULES.md</th><th class="n">solved, of 230</th><th class="n">opened it</th><th class="n">tokens read by all tries, millions</th></tr></thead><tbody>' + row("only named", q["named"], q["opened_named"], mil(q["tokens_in_all"][1])) + row("whole in the standing text", q["inside"], q["opened_inside"], mil(q["tokens_in_all"][0]), on=True) + "</tbody></table></div>")
    return out
N = T["tries"]; mil = lambda x: f"{x / 1e6:.1f}"; D = T["compared"]
def cmp(a, b): d = D[f"{a} minus {b}"]; return d["tries"], half(d["points"]), half(d["range"][0]), half(d["range"][1])
KEY = '<div class="cm-key">' + "".join(f'<span><i style="background:color-mix(in srgb,var({c}) 34%,var(--card));border:1px solid var({c})"></i>{t}</span>' for c, t in (("--c6", "standing text"), ("--c4", "task"), ("--c5", "mostly a result"), ("--c1", "mostly written by the model"), ("--mute", "result left out"))) + "</div>"
summary = C["rooms"][0]["summary"]; wrong = "the `read_journal` function may need to handle refunds as negative amounts when reading."; assert wrong in summary
inv = next(t for t in J("first_summaries_unchanged.json")["tries"] if (t["task"], t["run"]) == ("bundle-and-percent", 5)); U = J("first_summaries_unchanged.json")
i = inv["summary"].index("What you changed:"); says = inv["summary"][i:].strip()
hand = X["text"] + (S / "runs/long.py").read_text().split('FRESH = "')[1].split('"\n')[0].encode().decode("unicode_escape").replace("{text}", W["fresh"]["rooms"][0]["diff"].rstrip())
rules = (S.parents[1] / "src/world/project/RULES.md").read_text().rstrip()
row = lambda *c, on=False: f'<tr{" class=on" if on else ""}><td>{c[0]}</td>' + "".join(f'<td class="n">{x}</td>' for x in c[1:]) + "</tr>"
st = X["base_steps"]; calls = [i for i, s in enumerate(st) if s["kind"] == "tool"]; end = calls[X["small"]["calls"] - 1]
def last4():
    out = ""
    for i in calls[X["small"]["calls"] - 4:X["small"]["calls"]]:
        r = [x for x in st[i]["result"].strip().split("\n") if x.strip()]; out += say("", "the model asks", e(st[i]["name"].replace("read_file", "read").replace("run_command", "run").replace(" 2>&1", ""))) + say(" r", "the program answers", e("\n".join(r[:3] if len(r[0]) > 9 else r[:1] + r[2:3])) + "\n...")
    return out
NN = R0["notes"]
V = dict(READ=RT["read"], ADV=RT["adv"], TASK=e(X["text"]), N=N, SMALLCALLS=X["small"]["calls"], SMALLPROMPT=n(X["small"]["prompt"]), R8000=T["reached_8000"], LARGE=A["large"]["passed"], NOTHING=A["nothing"]["passed"], ENDTRY=last4(), KEY=KEY,
    CALLS=X["calls_before"], CALLS1=X["calls_before"] - 1, BEFORE=n(X["before_tokens"]), DROPAFTER=n(R0["drop"]["after"]), DROPCALLS=W["drop"]["calls"], COMPAFTER=n(R0["compact"]["after"]), COMPCALLS=C["calls"], SUMTOKENS=C["summary_calls"][0]["tokens_out"], FRESHAFTER=n(R0["fresh"]["after"]),
    GONE=e(re.search(r'^GONE = "(.*)"$', (S / "runs/long.py").read_text(), re.M)[1]), SUMMARY=e(summary).replace(e(wrong), "<mark>" + e(wrong) + "</mark>"), HANDOVER=e(hand), UNCH=U["count"], CLAIM=U["claims"], INVSAYS=e(says), INVTRUE=e(INV),
    RULESTOK=X["rules"]["tokens"], RULESFILE=f'<div class="cm-say p"><pre>{e(rules)}</pre></div>', NOTE1=e(NN["notes"].strip().removeprefix("- ")), NOTESBEFORE=n(NN["before"]), NOTESAFTER=n(NN["after"]), NOTESCALLS=W["notes"]["calls"], **RESULTS())
sys.stdout.write(re.sub(r"@@([A-Z_0-9]+)@@", lambda m: str(V.get(m[1], "PENDING-" + m[1])), sys.stdin.read()))
