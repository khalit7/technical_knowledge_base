"""Every number of the bake-off and the step table, for the page: writes src/data/facts.json (each @@key@@ in the parts)
and parts/26_js_rc_data.js (the figures' data). Reads src/data/runs.json (collect.py), src/data/steps.json (written by
hand from the lessons) and src/data/prose.json (result sentences written after the runs; a missing one prints PENDING).
Verdict rule (lesson 2, with the course's noise floor): gap of two arms' means divided by the larger of their pooled seed
spread and the floor for that measure (FineWeb rows' three seeds); 3 or more tells, under 3 is "cannot tell".
usage: python3 src/lesson/make_l20.py"""
import json, math, os, html
from decimal import Decimal, ROUND_HALF_UP

H = os.path.dirname(os.path.abspath(__file__)); DATA = os.path.join(H, "..", "data"); PARTS = os.path.join(H, "..", "parts")
runs = json.load(open(os.path.join(DATA, "runs.json")))
steps = json.load(open(os.path.join(DATA, "steps.json")))
prose = json.load(open(os.path.join(DATA, "prose.json"))) if os.path.exists(os.path.join(DATA, "prose.json")) else {}

ARMS = [  # key, name on the page (world README names), colour, short label for figures
    ("raw", "the raw pool", "var(--c4)", "raw pool"),
    ("first", "the first pipeline", "var(--c1)", "first pipeline"),
    ("first_noqual", "the first pipeline without quality", "var(--c5)", "without quality"),
    ("fineweb", "FineWeb rows", "var(--c6)", "FineWeb rows"),
    ("fwedu", "FineWeb-Edu", "var(--c2)", "FineWeb-Edu"),
    ("dclm", "DCLM-baseline", "var(--c3)", "DCLM-baseline"),
    ("fphrase", "FinePhrase", "var(--rc-fp)", "FinePhrase"),
]
MEAS = [  # key, label, lower is better, floor, chance, role
    ("bpb_c4_domains", "C4 bits per byte", True, 0.0114, None, "main"),
    ("hellaswag_acc", "HellaSwag", False, 0.0015, 0.25, "main"),
    ("arc_easy_acc", "ARC-Easy", False, 0.0041, 0.25, "main"),
    ("piqa_acc", "PIQA", False, 0.0033, 0.5, "main"),
    ("sciq_acc", "SciQ", False, 0.0053, 0.25, "main"),
    ("bpb_wikipedia", "Wikipedia bits per byte", True, 0.0139, None, "contrast"),
    ("bpb_raw_web", "raw web bits per byte", True, None, None, "contrast"),
    ("bpb_fineweb_edu", "FineWeb-Edu bits per byte", True, 0.0102, None, "contrast"),
]
F = {}


def d(x, n):  # exact half-up rounding, as text
    return str(Decimal(repr(x)).quantize(Decimal(1).scaleb(-n), rounding=ROUND_HALF_UP))


def vals(arm, m):
    return [s["final"][m] for s in runs["arms"].get(arm, []) if m in s["final"]]


def sd(v):
    if len(v) < 2: return None
    mu = sum(v) / len(v); return math.sqrt(sum((x - mu) ** 2 for x in v) / (len(v) - 1))


# raw web floor: FineWeb rows' seed spread on it, as for every other measure
fw_raw = vals("fineweb", "bpb_raw_web")
FLOOR = {m[0]: m[3] for m in MEAS}
# raw web: no course floor exists and FineWeb rows have one seed on it (the world reruns were dropped: they would repeat
# existing runs), so the largest course floor of any bits-per-byte reference (Wikipedia, 0.0139) stands in: a conservative choice
FLOOR["bpb_raw_web"] = max(m[3] for m in MEAS if m[0].startswith("bpb") and m[3] is not None)


def verdict(a, b, m):
    """a against b on measure m: (gap a-b, spread used, n spreads, word for a)."""
    return verdict_v(vals(a, m), vals(b, m), m)


def verdict_v(va, vb, m):
    """the same rule on two lists of per-seed values (used also for world runs that are not bake-off arms)."""
    if not va or not vb: return None
    lower = [x for x in MEAS if x[0] == m][0][2]
    gap = sum(va) / len(va) - sum(vb) / len(vb)
    dfs = (len(va) - 1) + (len(vb) - 1)
    pooled = math.sqrt(((len(va) - 1) * (sd(va) or 0) ** 2 + (len(vb) - 1) * (sd(vb) or 0) ** 2) / dfs) if dfs > 0 else 0.0
    fl = FLOOR[m]
    if fl is None: return dict(gap=gap, spread=None, n=None, word="floor pending")
    spread = max(pooled, fl); n = abs(gap) / spread
    better = (gap < 0) if lower else (gap > 0)
    word = "cannot tell" if n < 3 else ("better" if better else "worse")
    return dict(gap=gap, spread=spread, n=n, word=word, floor_used=spread == fl)


# raw web at the arms' own spreads (the borrowed floor's check, section 2): the largest two-seed spread any arm shows on raw web
RAW_SD = {a[0]: sd(vals(a[0], "bpb_raw_web")) for a in ARMS if sd(vals(a[0], "bpb_raw_web"))}
raw_sd_max_arm = max(RAW_SD, key=RAW_SD.get); raw_sd_max = RAW_SD[raw_sd_max_arm]
def raw_own(a):
    va, vb = vals(a, "bpb_raw_web"), vals("fineweb", "bpb_raw_web")
    return abs(sum(va) / len(va) - sum(vb) / len(vb)) / raw_sd_max


# ---- the bake-off table: means, seeds, and per measure the arms that cannot be told from the best
have = [a for a in ARMS if runs["arms"].get(a[0])]
best = {}
for m, label, lower, fl, ch, role in MEAS:
    ms = {a[0]: sum(vals(a[0], m)) / len(vals(a[0], m)) for a in have if vals(a[0], m)}
    if not ms: continue
    top = (min if lower else max)(ms, key=ms.get)
    grp = [a for a in ms if a == top or (verdict(a, top, m) or {}).get("word") == "cannot tell"]
    best[m] = dict(top=top, group=grp, means=ms)
nd = lambda m: 3 if m.startswith("bpb") else 3
def bk(role):  # one table per role: the main measure (with tokens and epochs), then the contrasts
    MS = [x for x in MEAS if x[5] == role]; rows = []
    for a, name, col, short in ARMS:
        rs = runs["arms"].get(a, [])
        ns = sorted({len(vals(a, m)) for m, *_ in MS} - {0})
        nsd = f' <span class="rc-n">({ns[0]} seed{"s" if ns[0] > 1 else ""})</span>' if len(ns) == 1 else ""
        lead = f'<td><b style="color:{col}">&#9632;</b> {name}{nsd}</td>'
        if not rs:
            rows.append(f'{lead}<td colspan="{len(MS) + (2 if role == "main" else 0)}" class="mute">PENDING(runs of {name})</td>' if role == "main" else f'{lead}<td colspan="{len(MS)}" class="mute">pending</td>'); continue
        ep = rs[0]["epochs"]; tok = rs[0]["recipe_tokens"]
        cells = [f'<td class="num">{tok/1e6:.1f}M</td><td class="num">{ep:.2f}</td>'] if role == "main" else []
        for m, label, lower, fl, ch, r in MS:
            v = vals(a, m)
            if not v: cells.append('<td class="num mute">not measured</td>'); continue
            mu = sum(v) / len(v); b = best.get(m)
            star = b and a in b["group"]
            cells.append(f'<td class="num{" rc-best" if star else ""}">{d(mu, 3)}{"<span class=rc-bm> best</span>" if star else ""}{"" if nsd else f'<span class="rc-n"> ({len(v)} seed{"s" if len(v) > 1 else ""})</span>'}</td>')
        rows.append(lead + "".join(cells))
    head = ('<tr><th>Arm</th>' + ('<th class="rc-r">Unique tokens</th><th class="rc-r">Epochs at 160M</th>' if role == "main" else "") +
            "".join(f'<th class="rc-r">{lbl}{"" if ch is None else f" (chance {ch})"}</th>' for m, lbl, lw, fl, ch, r in MS) + "</tr>")
    return '<div class="tw"><table class="rc-bk"><thead>' + head + "</thead><tbody>" + "".join(f"<tr>{x}</tr>" for x in rows) + "</tbody></table></div>"
# ---- section 2's per-measure list: the top arm, the arms that cannot be told from it, the arms clearly worse (spreads against the top)
NAME = {a[0]: a[1] for a in ARMS}
ORDER = ["bpb_c4_domains", "bpb_raw_web", "bpb_wikipedia", "arc_easy_acc", "hellaswag_acc", "piqa_acc", "sciq_acc"]
LBL = {"bpb_c4_domains": "C4 bits per byte (main measure)", "bpb_raw_web": "Raw web bits per byte", "bpb_wikipedia": "Wikipedia bits per byte",
       "arc_easy_acc": "ARC-Easy (chance 0.25)", "hellaswag_acc": "HellaSwag (chance 0.25)", "piqa_acc": "PIQA (chance 0.5)", "sciq_acc": "SciQ (chance 0.25)"}
items = []
for m in ORDER:
    b = best[m]; top = b["top"]; ms = b["means"]; lower = [x for x in MEAS if x[0] == m][0][2]
    srt = sorted(ms, key=ms.get, reverse=not lower)
    tied = [a for a in srt if a in b["group"] and a != top]
    worse = [a for a in srt if a not in b["group"] and a != "raw"]
    t = f'<b>{LBL[m]}</b>: best {NAME[top]} ({d(ms[top], 3)})'
    if tied: t += "; tied: " + ", ".join(f"{NAME[a]} ({d(ms[a], 3)})" for a in tied)
    if worse: t += "; worse: " + ", ".join(f"{NAME[a]} ({d(ms[a], 3)}, {d(verdict(a, top, m)['n'], 1)})" for a in worse)
    miss = [NAME[a[0]] for a in have if a[0] not in ms]
    if miss: t += "; not measured: " + ", ".join(miss)
    items.append("<li>" + t + ".</li>")
F["bk_list"] = '<ul class="rc-mlist">' + "".join(items) + "</ul>"
# ---- section 2's grid (round 4): arms as rows, measures as columns; each cell the mean and its verdict against that column's top arm
GH = {"bpb_c4_domains": "C4 bpb", "bpb_raw_web": "Raw web bpb", "bpb_wikipedia": "Wikipedia bpb", "arc_easy_acc": "ARC-Easy",
      "hellaswag_acc": "HellaSwag", "piqa_acc": "PIQA", "sciq_acc": "SciQ"}
grows = []
for a, name, col, short in ARMS:
    if a == "raw": continue
    cells = []
    for m in ORDER:
        b = best[m]; ms = b["means"]
        if a not in ms: cells.append('<td class="num mute">not measured</td>'); continue
        if a == b["top"]: cells.append(f'<td class="num rc-best">{d(ms[a], 3)} <b>best</b></td>')
        elif a in b["group"]: cells.append(f'<td class="num rc-best">{d(ms[a], 3)} tied</td>')
        else: cells.append(f'<td class="num">{d(ms[a], 3)} <span class="rc-wv">worse {d(verdict(a, b["top"], m)["n"], 1)}</span></td>')
    grows.append(f'<tr><td><b style="color:{col}">&#9632;</b> {short}</td>' + "".join(cells) + "</tr>")
F["bk_grid"] = ('<div class="tw"><table class="rc-grid"><thead><tr><th>Arm</th>' + "".join(f'<th class="rc-r">{GH[m]}</th>' for m in ORDER) +
                "</tr></thead><tbody>" + "".join(grows) + "</tbody></table></div>")
F["v_first_fineweb_arc"] = d(verdict("first", "fineweb", "arc_easy_acc")["n"], 1)
F["v_first_fineweb_arc_w"] = verdict("first", "fineweb", "arc_easy_acc")["word"]
F["bk_table"] = bk("main")
F["bk_table_contrast"] = bk("contrast")
for m in best:
    nm = {a[0]: a[1] for a in ARMS}
    F["bk_best_" + m] = ", ".join(nm[a] for a in best[m]["group"])
F["bk_floor_raw"] = "pending" if FLOOR["bpb_raw_web"] is None else d(FLOOR["bpb_raw_web"], 4)
for a, name, col, short in ARMS:
    for m, *_ in MEAS:
        v = vals(a, m)
        F[f"bk_{a}_{m}"] = d(sum(v) / len(v), 3) if v else "pending"
    rs = runs["arms"].get(a, [])
    F[f"bk_{a}_seeds"] = str(len(rs))
    F[f"bk_{a}_tok"] = f'{rs[0]["recipe_tokens"]/1e6:.1f}M' if rs else "pending"
    F[f"bk_{a}_ep"] = f'{rs[0]["epochs"]:.2f}' if rs else "pending"

# pairwise verdicts the prose quotes: every arm against FineWeb rows and against the first pipeline without quality
pairs = []
for ref in ["fineweb", "first_noqual"]:
    for a, name, col, short in ARMS:
        if a == ref: continue
        for m, label, *_ in MEAS:
            v = verdict(a, ref, m)
            if v is None: continue
            key = f"v_{a}_{ref}_{m}"
            F[key] = v["word"] if v["n"] is None else f'{v["word"]} ({d(v["gap"], 3 if m.startswith("bpb") else 3)}, {d(v["n"], 1)} spreads of {d(v["spread"], 4)})'
            pairs.append(dict(arm=a, ref=ref, m=m, **{k: v[k] for k in ["gap", "spread", "n", "word"]}))

# full verdict table for Advanced: each arm against FineWeb rows
vt = ['<tr><th>Arm against FineWeb rows</th>' + "".join(f'<th>{lbl}</th>' for m, lbl, *_ in MEAS) + "</tr>"]
for a, name, col, short in ARMS:
    if a == "fineweb" or not runs["arms"].get(a): continue
    cells = []
    for m, *_ in MEAS:
        v = verdict(a, "fineweb", m)
        cells.append("<td class=\"mute\">not measured</td>" if v is None else (f"<td>{v['word']}</td>" if v["n"] is None else
                     f'<td>{v["word"]}<br><span class="small">{d(v["gap"], 4)}; {d(v["n"], 1)} of {d(v["spread"], 4)}</span></td>'))
    vt.append(f"<tr><td>{name}</td>" + "".join(cells) + "</tr>")
F["bk_verdicts"] = '<div class="tw"><table class="rc-vt">' + "".join(vt) + "</table></div>"

# per-seed table for Advanced
st = ['<tr><th>Run</th><th>Source</th>' + "".join(f'<th class="num">{lbl}</th>' for m, lbl, *_ in MEAS) + "</tr>"]
for a, name, col, short in ARMS:
    for s in runs["arms"].get(a, []):
        st.append(f'<tr><td>{name}, seed {s["seed"]}</td><td class="small">{html.escape(s["source"])}</td>' +
                  "".join(f'<td class="num">{d(s["final"][m], 4) if m in s["final"] else "not measured"}</td>' for m, *_ in MEAS) + "</tr>")
F["bk_seeds"] = '<div class="tw"><table class="rc-st">' + "".join(st) + "</table></div>"
rr = runs.get("reruns", [])
F["bk_reruns"] = "; ".join(f'{x["run"].replace("_eval", "")}: {"matches" if x["identical"] else "DOES NOT match"} (C4 in the world run {d(x["world"], 5)}, evaluated again in bf16 {d(x["rerun"], 5)})' for x in rr) or "pending"

# samples and the raw web set
smp = runs.get("samples", {})
for k, v in smp.items():
    F[f"smp_{k}_docs"] = f'{v["docs"]:,}'; F[f"smp_{k}_tokens"] = f'{v["tokens"]/1e6:.1f}M'; F[f"smp_{k}_rev"] = v["revision"][:8]
rw = runs.get("raw_web")
if rw:
    for k in ["pages", "empty", "not_english", "url_overlap", "text_overlap", "english_clean", "kept_docs", "bytes"]:
        F["rw_" + k] = f'{rw[k]:,}'

# ---- "which run is which": every training set the page quotes (world numbers.json for the world's runs, runs.json for the bake-off)
WN = json.load(open(os.path.join(H, "..", "..", "..", "src", "world", "numbers.json")))
def wrun(rec):
    rs = [v for k, v in WN["runs"].items() if k.rsplit("_s", 1)[0] == rec]
    c4 = [r["final"]["bpb_c4_domains"] for r in rs]
    tok = WN["recipes"].get(rec, {}).get("tokens") or json.load(open(os.path.expanduser(f"~/kb_data/data/world/runs/{rec}_s0/result.json")))["recipe_tokens"]
    ep = WN["recipes"].get(rec, {}).get("epochs_at_160M") or rs[0]["epochs"]
    return len(rs), sum(c4) / len(c4), tok, ep
DCLM_FT = "DCLM's fastText classifier (OpenHermes 2.5 and ELI5 against web text), top 10%"
RT = [("the raw pool on WET text", "WET", "none: a random 6% of the pool's pages, any language", "raw_wet", "lesson 2"),
      ("the first pipeline without quality, on WET text", "WET", "stages 1 and 3 to 6 (no extraction, no quality stage)", "first_wet", "lessons 2 to 6"),
      ("the first pipeline on WET text, quality top 10%", "WET", "stages 1 and 3 to 6, then stage 7: " + DCLM_FT, "first_wet_q", "lesson 7"),
      ("random pages, size of that", "WET", "a random sample as large as the row above (its control)", "first_wet_r", "lesson 7"),
      ("the raw pool", "trafilatura", "none: a random 6% of the pool's pages, any language", "raw", "section 2"),
      ("the first pipeline without quality", "trafilatura", "stages 1 to 6 (URL filter, extraction, language ID, rules, exact and near-duplicate removal)", "first_noqual", "section 2"),
      ("the first pipeline", "trafilatura", "all seven stages; stage 7: " + DCLM_FT, "first", "section 2"),
      ("random pages, size of the first pipeline", "trafilatura", "a random sample as large as the first pipeline (its control)", "first_r", "section 2"),
      ("FineWeb rows", "trafilatura", "FineWeb v1.4.0's own pipeline on its own extraction (rules, MinHash per crawl; no classifier)", "fineweb", "section 2")]
rt = ['<tr><th>Name on this page</th><th>Text</th><th>What was removed or kept</th><th class="rc-r">Unique tokens</th><th class="rc-r">Epochs at 160M</th><th class="rc-r">Seeds</th><th class="rc-r">C4 bits per byte</th><th>Used in</th></tr>']
for name, txt, filt, rec, used in RT:
    n, c4, tok, ep = wrun(rec)
    rt.append(f'<tr><td><b>{name}</b></td><td>{txt}</td><td>{filt}</td><td class="num">{tok/1e6:,.1f}M</td><td class="num">{ep:.2f}</td><td class="num">{n}</td><td class="num">{d(c4, 3)}</td><td>{used}</td></tr>')
for a, name, filt in [("fwedu", "FineWeb-Edu sample", "FineWeb pages a classifier trained on Llama-3-70B grades scores 3 or more of 5"),
                      ("dclm", "DCLM-baseline sample", "DCLM's pool (resiliparse text), rules, deduplication, then " + DCLM_FT),
                      ("fphrase", "FinePhrase sample", "FineWeb-Edu pages rewritten by SmolLM2-1.7B (four prompt families)")]:
    rs = runs["arms"].get(a, [])
    if not rs: continue
    c4 = [r["final"]["bpb_c4_domains"] for r in rs]
    rt.append(f'<tr><td><b>{name}</b></td><td>its own</td><td>{filt}</td><td class="num">{rs[0]["recipe_tokens"]/1e6:,.1f}M</td><td class="num">{rs[0]["epochs"]:.2f}</td><td class="num">{len(rs)}</td><td class="num">{d(sum(c4)/len(c4), 3)}</td><td>section 2</td></tr>')
# quality top 10% against random pages of the same size, on trafilatura text (world runs first_s0..2 and first_r_s0..1):
# lesson 7 measured this on WET text only; the page states it (section 2)
def wv(rec, m): return [v["final"][m] for k, v in WN["runs"].items() if k.rsplit("_s", 1)[0] == rec and m in v["final"]]
for m, *_ in MEAS:
    if m == "bpb_raw_web": continue
    v = verdict_v(wv("first", m), wv("first_r", m), m)
    F[f"qr_{m}"] = f'{v["word"]} ({d(v["gap"], 3)}, {d(v["n"], 1)} spreads of {d(v["spread"], 4)})'
    F[f"qr_{m}_n"] = d(v["n"], 1)
F["qr_first_c4"] = d(sum(wv("first", "bpb_c4_domains")) / 3, 3); F["qr_r_c4"] = d(sum(wv("first_r", "bpb_c4_domains")) / 2, 3)
F["raw_sd_max"] = d(raw_sd_max, 3); F["raw_sd_max_arm"] = [x[1] for x in ARMS if x[0] == raw_sd_max_arm][0]
for a in ["first", "fwedu", "dclm", "fphrase"]: F[f"raw_own_{a}"] = d(raw_own(a), 1)
F["runs_table"] = '<div class="tw"><table class="rc-runs">' + "".join(rt) + "</table></div>"

# ---- the step table (section 1), from the lessons
VC = {"better": "rc-good", "worse": "rc-bad", "inflated": "rc-bad", "cannot tell": "rc-ct", "split": "rc-split", "measured": "rc-meas", "pending": "rc-pend"}
VW = {"better": "&#10003; better", "worse": "&#10007; worse", "inflated": "&#10007; score inflated", "cannot tell": "? cannot tell", "split": "&#8646; split", "measured": "counted, no training", "pending": "pending"}
tr = ['<tr><th>Lesson</th><th>Step (what changed)</th><th>Against</th><th>What sparrow measured</th><th>Verdict</th></tr>']
for r in steps["rows"]:
    note = f'<br><span class="small">{r["verdict_note"]}</span>' if r.get("verdict_note") else ""
    dr = ' <span class="small mute">(lesson in review: numbers may change)</span>' if r.get("draft") else ""
    tr.append(f'<tr><td class="num">[[L{r["lesson"]}|lesson {r["lesson"]}]]</td><td>{r["step"]}{dr}</td><td>{r["against"]}</td><td>{r["result"]}</td>'
              f'<td class="{VC[r["verdict"]]}">{VW[r["verdict"]]}{note}</td></tr>')
F["steps_table"] = '<div class="tw"><table class="rc-steps">' + "".join(tr) + "</table></div>"
cnt = {}
for r in steps["rows"]: cnt[r["verdict"]] = cnt.get(r["verdict"], 0) + 1
for k, v in cnt.items(): F["steps_n_" + k.replace(" ", "_")] = str(v)
F["steps_n"] = str(len(steps["rows"]))
F["steps_n_trained"] = str(sum(1 for r in steps["rows"] if r["verdict"] != "measured"))

for k in ["bake_reading", "bake_slogan", "bake_summary"]: F[k] = f"PENDING({k})"
for k, v in prose.items(): F[k] = v
OLDF = json.load(open(os.path.join(DATA, "old_pc_facts.json")))  # facts of the copied pretraining_corpora units (git HEAD, 2026-10-14)
for k, v in OLDF.items():
    if k not in F: F[k] = str(v)
F["old_worth"] = open(os.path.join(DATA, "old_worth.html")).read()
rt = os.path.join(DATA, 'reading_time.json')
for k, v in (json.load(open(rt)) if os.path.exists(rt) else {'read_min': '?', 'aside_min': '?', 'adv_min': '?'}).items(): F[k] = str(v)
json.dump(F, open(os.path.join(DATA, "facts.json"), "w"), indent=0, ensure_ascii=False)

# ---- figure data
fig = dict(arms=[dict(key=a, name=n, col=c, short=s, runs=[dict(seed=x["seed"], **x["final"]) for x in runs["arms"].get(a, [])]) for a, n, c, s in ARMS],
           meas=[dict(key=m, label=l, lower=lw, floor=FLOOR[m], chance=ch, role=r) for m, l, lw, fl, ch, r in MEAS],
           best={m: [b["top"]] + [a for a in b["group"] if a != b["top"]] for m, b in best.items()},
           steps=[dict(lesson=r["lesson"], short=r["short"], group=r["group"], step=r["step"], against=r["against"], result=r["result"], verdict=r["verdict"], note=r.get("verdict_note", ""), draft=bool(r.get("draft"))) for r in steps["rows"]])
open(os.path.join(PARTS, "26_js_rc_data.js"), "w").write("// written by src/lesson/make_l20.py from src/data/runs.json and steps.json; do not edit by hand\nwindow.RCD=" + json.dumps(fig, separators=(",", ":")) + ";\n")
print(len(F), "facts;", {a: len(runs["arms"].get(a, [])) for a, *_ in ARMS})
