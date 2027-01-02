"""make_l0_data.py: writes parts/22_js_it0_data.js (window.IT0D, the figures' data) and out/prose.json (every number the
text quotes, as @@key@@) from the condensed runs in out/ (l0_s<seed>.json trained, l0_s<seed>_u.json untrained, written by
l0_condense.py from l0_measure.py) and the world's facts.json. Run by build.sh; fails loudly if a file is missing.
Spread across seeds: the three seeds' values are printed with their range (min to max); a difference smaller than that
range is "cannot tell" on the page."""
import json, os, statistics, sys
from decimal import Decimal, ROUND_HALF_UP
H = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(H, "out")
IT = os.environ.get("IT_WORLD", os.path.expanduser("~/kb_data/interp/world"))
SEEDS = [0, 1, 2]


def q(x, nd=2):
    """exact half-up rounding to nd decimals, as text"""
    t = str(Decimal(repr(float(x))).quantize(Decimal(1).scaleb(-nd), rounding=ROUND_HALF_UP))
    return t[1:] if t.startswith("-") and set(t[1:]) <= set("0.") else t      # no "-0.00"


def pct(x): return q(100 * x, 0)


def load(name):
    p = os.path.join(OUT, name)
    if not os.path.exists(p): raise SystemExit("missing " + p + " (run l0_measure.py and l0_condense.py)")
    return json.load(open(p))


C = load("choice.json")                                        # the three people the page follows
WF = C["facts"]                                                # the three people's rows of facts.json, copied by l0_choose.py
S = [load(f"l0_s{s}.json") for s in SEEDS]
U = [load(f"l0_s{s}_u.json") for s in SEEDS]
D2 = [load(f"l0_s{s}_d2.json") for s in SEEDS]          # a second draw of pairs (random.Random(2000 + c))
TW = load("towns.json"); V1 = load("v1_note.json")
P = {}
p1, p2, p3 = WF["p1"], WF["p2"], WF["p3"]
for k, p in (("p1", p1), ("p2", p2), ("p3", p3)):
    P[k + "_name"] = p["name"]; P[k + "_first"] = p["first"]; P[k + "_town"] = p["town"]; P[k + "_country"] = p["country"]; P[k + "_rung"] = p["rung"]
P.update(n_people=C["n_people"], n_towns=C["n_towns"], n_countries=C["n_countries"], n_towns_per=C["n_towns"] // C["n_countries"])

# the p1 pair in each seed
pairs = [s["p1"]["pair"] for s in S]
for i, pr in enumerate(pairs):
    assert pr and pr["r"] == p2["id"] and (pr["d"] == p3["id"]), ("p1's pair differs in seed", i, pr)
P["p1_p"] = q(pairs[0]["p_clean"]); P["p1_p_s1"] = q(pairs[1]["p_clean"]); P["p1_p_s2"] = q(pairs[2]["p_clean"])

# accuracy by rung
rungs = sorted(int(r) for r in S[0]["acc"])
acc = [[s["acc"][str(r)]["right"] / s["acc"][str(r)]["n"] for r in rungs] for s in S]
for j, r in enumerate(rungs):
    P[f"acc_r{r}"] = " / ".join(pct(a[j]) + "%" for a in acc)
P["n_rung"] = S[0]["acc"][str(rungs[0])]["n"]
P["rungs_text"] = ", ".join(f"{r:,}" for r in rungs[:-1]) + " or " + f"{rungs[-1]:,}"; P["rung_top"] = rungs[-1]

NB = len(S[0]["real"]["of"])
def curve(s, kind, role): return [x["mean"] if x else None for x in s[kind][role]]
seeds = [dict(real_nl=curve(s, "real", "name_last"), real_of=curve(s, "real", "of"), real_name=curve(s, "real", "name"),
              ctl_nl=curve(s, "ctl", "name_last"), ctl_of=curve(s, "ctl", "of"),
              real_all=s["name_all"]["share_name_all"], ctl_all=s["name_all"]["ctl_share_name_all"], own_all=s["name_all"]["ctl_own_name_all"],
              best=s["best_piece"], n_pairs=s["n_pairs"], n_ctl=s["n_ctl"]) for s in S]
for i, sd in enumerate(seeds): P[f"n_pairs_s{i}"] = sd["n_pairs"]; P[f"n_ctl_s{i}"] = sd["n_ctl"]

pr0 = pairs[0]; nl = pr0["name_last"]; n = pr0["n"]
grid = pr0["share"]
toks = S[0]["p1"]["toks"]
P.update(n_tok=n, p1_pieces=nl, p1_pieces_text='", "'.join(t for t in toks[1:nl + 1]), lens_n=S[0]["n_right"])
# the block the stepper shows: the middle one (after block 3 of 6); the piece: the name's piece whose copy alone restores most there
best_b = NB // 2
best_t = max(range(1, nl + 1), key=lambda t: grid[best_b][t])
gall = pr0["share_name_all"]
pp = lambda sh: pr0["p_corr"] + sh * (pr0["p_clean"] - pr0["p_corr"])
P.update(best_b=best_b, pair_p_clean=q(pr0["p_clean"]), pair_p_corr=q(pr0["p_corr"], 4), pair_p_nl=q(pp(grid[best_b][best_t]), 3), best_piece_text=toks[best_t], pair_p_all=q(pp(gall[best_b])),
         pair_share_nl=q(grid[best_b][best_t]), pair_share_all=q(gall[best_b]))
P["run_minutes"] = round(sum(s.get("seconds", 0) for s in S + U + D2) / 60) or 1
D = dict(people=dict(p1=p1, p2=p2, p3=p3), toks=S[0]["p1"]["toks"], ans=S[0]["p1"]["ans"], name_last=nl,
         attn=[[round(statistics.fmean(h[t] for h in blk), 4) for t in range(n)] for blk in S[0]["p1"]["attn"]],
         attn_heads=[[[round(v, 3) for v in h] for h in blk] for blk in S[0]["p1"]["attn"]],
         lens_p1=[s["p1"]["lens"] for s in S], lens_med=[s["lens_median"] for s in S], top_p1=S[0]["p1"]["top"],
         grid=grid, grid_all=gall, best_b=best_b, best_t=best_t, p_clean=pr0["p_clean"], p_corr=pr0["p_corr"], p_corr_own=pr0["p_corr_own"],
         seeds=seeds, untrained=[dict(p_clean=u["p_clean"], p_corr=u["p_corr"], n=u["n_pairs"]) for u in U],
         acc=dict(rungs=rungs, s=[[round(a, 4) for a in row] for row in acc]),
         first_top1=[s["first_top1"] for s in S], attn_mean=[s["attn"] for s in S], by_rung=[s["by_rung"] for s in S])
open(os.path.join(H, "..", "parts", "22_js_it0_data.js"), "w").write(
    "// written by src/lesson0/make_l0_data.py from src/lesson0/out/*.json; do not edit by hand\nwindow.IT0D=" +
    json.dumps(D, separators=(",", ":")) + ";\n")

# ---- prose: every number the text quotes, seeds 0 / 1 / 2 ----
tri = lambda vals, f=q: " / ".join(f(v) for v in vals)
for b in range(NB):
    P[f"all_b{b}"] = tri([sd["real_all"][b] for sd in seeds]); P[f"of_b{b}"] = tri([sd["real_of"][b] for sd in seeds])
    P[f"lens_med_b{b}"] = " / ".join(str(int(s["lens_median"][b])) for s in S); P[f"lens_p1_b{b}"] = " / ".join(str(s["p1"]["lens"][b]) for s in S)
for b in range(NB - 1):
    P[f"attn_name_b{b + 1}"] = tri([statistics.fmean(s["attn"]["name"][b]) for s in S])
    P[f"attn_nl_b{b + 1}"] = tri([statistics.fmean(s["attn"]["name_last"][b]) for s in S])
    P[f"attn_bos_b{b + 1}"] = tri([statistics.fmean(s["attn"]["bos"][b]) for s in S])
P["nl_max"] = q(max(max(abs(v) for v in sd["real_nl"][:NB - 1]) for sd in seeds), 3)
P["name_piece_max"] = q(max(max(abs(v) for v in sd["real_name"][:NB - 1]) for sd in seeds), 2)
P["ctl_all_max"] = q(max(max(abs(v) for v in sd["ctl_all"]) for sd in seeds), 3)
P["ctl_nl_max"] = q(max(max(abs(v) for v in sd["ctl_nl"]) for sd in seeds), 3)
own = [v for sd in seeds for v in sd["own_all"][:NB - 1]]; P["own_min"] = q(min(own)); P["own_max"] = q(max(own))
P["u_p_clean"] = tri([u["p_clean"] for u in U], lambda v: q(v, 5)); P["u_p_corr"] = tri([u["p_corr"] for u in U], lambda v: q(v, 5))
P["chance_tok"] = q(1 / 8192, 5)
P["p_clean_mean"] = tri([s["p_clean"] for s in S]); P["p_corr_mean"] = tri([s["p_corr"] for s in S], lambda v: q(v, 3))
P["n_pairs"] = " / ".join(str(sd["n_pairs"]) for sd in seeds); P["n_ctl"] = " / ".join(str(sd["n_ctl"]) for sd in seeds)
P["n_right"] = " / ".join(str(s["n_right"]) for s in S); P["n_right_all"] = C["n_right_all"]
P["p1_lens_b5"] = str(S[0]["p1"]["lens"][5]); P["p1_top_b1"] = '", "'.join(S[0]["p1"]["top"][1])
pp1 = [s["p1"]["pair"] for s in S]
for b in range(NB):
    P[f"p1all_b{b}"] = tri([p["share_name_all"][b] for p in pp1]); P[f"p1of_b{b}"] = tri([p["share"][b][p["n"] - 1] for p in pp1])
# ---- v2 (after review): seed 0 in the prose, triples in the table; the best single piece; the control's tail; pair-draw noise
for b in range(NB):
    P[f"all0_b{b}"] = q(seeds[0]["real_all"][b]); P[f"of0_b{b}"] = q(seeds[0]["real_of"][b]); P[f"best0_b{b}"] = q(seeds[0]["best"][b])
    P[f"bestp_b{b}"] = tri([sd["best"][b] for sd in seeds]); P[f"p1all0_b{b}"] = q(pairs[0]["share_name_all"][b])
    P[f"p1of0_b{b}"] = q(pairs[0]["share"][b][pairs[0]["n"] - 1])
    P[f"attn0_b{b + 1}"] = q(statistics.fmean(S[0]["attn"]["name"][b])) if b < NB - 1 else ""
for b in range(NB):
    P[f"lens_p1_b{b}_s0"] = str(S[0]["p1"]["lens"][b]); P[f"lens_med0_b{b}"] = str(int(S[0]["lens_median"][b]))
P["attn_spread"] = q(max(abs(statistics.fmean(s["attn"]["name"][b]) - statistics.fmean(S[0]["attn"]["name"][b])) for s in S for b in range(NB - 1)))
P["ge03"] = tri([s["best_piece_ge03"] for s in S], pct); P["ge03_0"] = pct(S[0]["best_piece_ge03"])
P["p1_pfirst"] = q(pairs[0]["pfirst_clean"]); P["p1_p_all3"] = tri([pr["p_clean"] for pr in pairs])
P["p_clean0"] = q(S[0]["p_clean"]); P["p_clean_med0"] = q(S[0]["p_clean_median"])
T0 = [s["ctl_tail"] for s in S]
P["ctl_over01"] = " / ".join(str(t["over01"]) for t in T0); P["ctl_n"] = " / ".join(str(t["n"]) for t in T0)
P["ctl_over01_0"] = str(T0[0]["over01"]); P["ctl_n0"] = str(T0[0]["n"]); P["ctl_tail_max"] = tri([t["max"] for t in T0]); P["ctl_tail_max0"] = q(T0[0]["max"])
P["ctl_all_max0"] = q(max(seeds[0]["ctl_all"]), 4); P["ctl_all_max3"] = tri([max(sd["ctl_all"]) for sd in seeds], lambda v: q(v, 4))
P["p1_ctl_max0"] = q(max(pairs[0]["ctl_share_name_all"][:NB - 1]), 3)
own0 = seeds[0]["own_all"][:NB - 1]; P["own12"] = "; ".join(q(min(sd["own_all"][:NB - 1])) + " to " + q(max(sd["own_all"][:NB - 1])) for sd in seeds[1:]); P["own0_min"] = q(min(own0)); P["own0_max"] = q(max(own0))
um = max(max(u["p_clean"], u["p_corr"]) for u in U); import math
P["u_pair_max"] = tri([u["p_max_pair"] for u in U], lambda v: f"{v:.0e}".replace("e-0", " x 10^-").replace("e-", " x 10^-"))
P["u_below"] = f"{10 ** math.ceil(-math.log10(um) - 1):,}" if um > 0 else "any"
P["pd_max"] = q(max([abs(a - b) for s, d in zip(S, D2) for a, b in zip(s["name_all"]["share_name_all"], d["name_all"]["share_name_all"])] +
                    [abs(a["mean"] - b["mean"]) for s, d in zip(S, D2) for a, b in zip(s["real"]["of"], d["real"]["of"])] +
                    [abs(a - b) for s, d in zip(S, D2) for a, b in zip(s["best_piece"], d["best_piece"])]))
P["seed_spread"] = q(max(max(sd[k][b] for sd in seeds) - min(sd[k][b] for sd in seeds) for k in ("real_all", "real_of", "best") for b in range(NB)))
P["tw_first"] = TW["p1_first"]; P["tw_shared"] = ", ".join(TW["p1_first_shared"]); P["tw_n_sharing"] = TW["n_sharing"]; P["tw_pieces"] = '", "'.join(TW["pieces"][TW["p1_town"]])
# the verdict rule (course-wide, lesson 1 defines it); every comparison here is paired: two measurements on the same seeds
rng = lambda v: q(min(v)) + " to " + q(max(v)) if q(min(v)) != q(max(v)) else q(min(v))
for b in range(NB):
    for key, name in (("real_all", "rall"), ("best", "rbest"), ("real_of", "rof"), ("ctl_all", "rctl")):
        P[f"{name}_b{b}"] = rng([sd[key][b] for sd in seeds])
    P[f"ctl_b{b}"] = tri([sd["ctl_all"][b] for sd in seeds])
def verdict(tag, a, b_):
    """paired (the same seeds measured twice): the per-seed differences against zero; counts when every seed's difference
    lies beyond zero, on the same side, by more than the differences' own spread (largest minus smallest)"""
    d = [x - y for x, y in zip(a, b_)]; spread = max(d) - min(d)
    ok = all(v > spread for v in d) or all(v < -spread for v in d)
    P[f"v_{tag}_d"] = tri(d); P[f"v_{tag}_spread"] = q(spread); P[f"v_{tag}"] = "counts" if ok else "cannot tell"
verdict("namepiece", [sd["real_all"][3] for sd in seeds], [sd["best"][3] for sd in seeds])
verdict("namectl", [sd["real_all"][3] for sd in seeds], [sd["ctl_all"][3] for sd in seeds])
verdict("name35", [sd["real_all"][3] for sd in seeds], [sd["real_all"][5] for sd in seeds])
verdict("of56", [sd["real_of"][6] for sd in seeds], [sd["real_of"][5] for sd in seeds])
P["tw_npieces"] = {2: "two", 3: "three", 4: "four", 5: "five", 6: "six"}[len(TW["pieces"][TW["p1_town"]])]
P["v1_letter"] = q(V1["letter_share_b0"])
P["pair_p_corr_all"] = tri([p["p_corr"] for p in pp1], lambda v: q(v, 3))

# ---- Advanced tables (parts/30_tab_adv_b.html, written here) ----
RO = ["eot", "name", "name_last", "lives", "in", "the", "town", "of"]
RN = {"eot": "start token", "name": "name, earlier pieces", "name_last": "name, last piece", "lives": '" lives"', "in": '" in"',
      "the": '" the"', "town": '" town"', "of": '" of" (last)'}
def cell(v): return "" if v is None else q(v)
h = ['<section id="it-a1">\n<h2>A1 Accuracy by rung and by wording, three seeds</h2>',
     '<p>Extends section 2. Each cell: the share of the rung\'s people whose whole town magpie produces (greedy, exact), seeds 0 / 1 / 2. '
     'Wordings 1 to 8 appear in training; 9 and 10 never do. Wording 1 is the lesson\'s prompt.</p>',
     '<div class="tw"><table><thead><tr><th>wording</th>' + "".join(f"<th>rung {r}</th>" for r in rungs) + "</tr></thead><tbody>"]
TPLS = C.get("templates") or []
for k in range(len(S[0]["acc"]["1"]["acc_by_tpl"])):
    lab = f"{k + 1}" + (" (never trained)" if k >= 8 else "")
    if k < len(TPLS): lab += ": " + TPLS[k].replace("{p}", "&lt;person&gt;").replace("{a}", "&lt;town&gt;")
    h.append(f"<tr><td>{lab}</td>" + "".join("<td>" + " / ".join(pct(s["acc"][str(r)]["acc_by_tpl"][k]) + "%" for s in S) + "</td>" for r in rungs) + "</tr>")
h.append("</tbody></table></div>\n</section>")
h.append('<section id="it-a2">\n<h2>A2 Every position and block</h2>\n<p>Extends sections 4 and 5. P is the probability of the clean person\'s whole town. Mean restored share over pairs, by the role a position plays, after each block (0: before any block). '
         'Three rows per role: seeds 0, 1 and 2. "Control": the donor lives in the corrupted person\'s own town.</p>')
h.append('<p><b>Every piece of the name copied at once</b> (sections 4 and 5)</p><div class="tw"><table><thead><tr><th>donor</th><th>seed</th>' + "".join(f"<th>{b}</th>" for b in range(NB)) + "</tr></thead><tbody>")
for key, lab in (("real_all", "the clean person"), ("ctl_all", "same-town donor"), ("own_all", "same-town donor: P(own town) after / before")):
    for i, sd in enumerate(seeds):
        h.append(f"<tr><td>{lab if i == 0 else ''}</td><td>{i}</td>" + "".join("<td>" + cell(v) + "</td>" for v in sd[key]) + "</tr>")
h.append("</tbody></table></div>")
h.append('<p><b>The whole name, by rung</b> (seeds 0 / 1 / 2). The rungs 1 and 10 rows rest on the few people of those rungs each seed answers right.</p><div class="tw"><table><thead><tr><th>rung</th>' + "".join(f"<th>{b}</th>" for b in range(NB)) + "</tr></thead><tbody>")
for g in S[0]["name_all_by_rung"]:
    h.append(f"<tr><td>{g}</td>" + "".join("<td>" + " / ".join(q(s["name_all_by_rung"][g][b]) if g in s["name_all_by_rung"] else "n/a" for s in S) + "</td>" for b in range(NB)) + "</tr>")
h.append("</tbody></table></div>")
for kind, title in (("real", "The copy from the clean person, one position at a time"), ("ctl", "Control: the copy from a same-town donor")):
    h.append(f'<p><b>{title}</b></p><div class="tw"><table><thead><tr><th>position</th><th>seed</th>' + "".join(f"<th>{b}</th>" for b in range(NB)) + "</tr></thead><tbody>")
    for ro in RO:
        for i, s in enumerate(S):
            h.append(f"<tr><td>{RN[ro] if i == 0 else ''}</td><td>{i}</td>" + "".join("<td>" + cell(x and x["mean"]) + "</td>" for x in s[kind][ro]) + "</tr>")
    h.append("</tbody></table></div>")
h.append('<p>By rung, <b>seed 0 only</b> (mean share at the name\'s last piece and at " of"), with the number of pairs:</p><div class="tw"><table><thead><tr><th>rung</th><th>pairs</th><th>position</th>' + "".join(f"<th>{b}</th>" for b in range(NB)) + "</tr></thead><tbody>")
for g, v in S[0]["by_rung"].items():
    for pos, key in (("name, last piece", "name_last"), ('" of"', "of")):
        h.append(f"<tr><td>{g if key == 'name_last' else ''}</td><td>{v['n'] if key == 'name_last' else ''}</td><td>{pos}</td>" + "".join("<td>" + cell(x) + "</td>" for x in v[key]) + "</tr>")
h.append("</tbody></table></div>\n</section>")
h.append('<section id="it-a3">\n<h2>A3 The lens and attention over every person</h2>\n<p>Extends section 3. The first block after which the town\'s first piece is the lens\'s top guess at " of", over the people each seed answers right (a count of people per block; for a person answered right it is top at block 6 at the latest).</p>')
h.append('<div class="tw"><table><thead><tr><th>seed</th><th>rung</th>' + "".join(f"<th>{b}</th>" for b in range(NB)) + "</tr></thead><tbody>")
for i, s in enumerate(S):
    for r in rungs:
        L = s["first_top1"][str(r)]
        h.append(f"<tr><td>{i if r == 1 else ''}</td><td>{r}</td>" + "".join(f"<td>{sum(1 for x in L if x == b)}</td>" for b in range(NB)) + "</tr>")
h.append("</tbody></table></div>")
h.append('<p>Attention from " of", mean over the people each seed answers right and over the 6 heads of each block: the total weight on the name\'s pieces, on its last piece, and on the start token.</p><div class="tw"><table><thead><tr><th>seed</th><th>on</th>' + "".join(f"<th>block {b + 1}</th>" for b in range(NB - 1)) + "</tr></thead><tbody>")
for i, s in enumerate(S):
    for key, lab in (("name", "the name"), ("name_last", "its last piece"), ("bos", "start token")):
        m = s["attn"][key]
        h.append(f"<tr><td>{i if key == 'name' else ''}</td><td>{lab}</td>" + ("".join("<td>" + q(statistics.fmean(blk)) + "</td>" for blk in m) if m else "<td>n/a</td>") + "</tr>")
h.append("</tbody></table></div>\n</section>")
open(os.path.join(H, "..", "parts", "30_tab_adv_b.html"), "w").write("<!-- written by src/lesson0/make_l0_data.py; do not edit by hand -->\n" + "\n".join(h) + "\n")

json.dump(P, open(os.path.join(OUT, "prose.json"), "w"), indent=0, sort_keys=True)
print("IT0D and prose.json:", len(P), "numbers")
