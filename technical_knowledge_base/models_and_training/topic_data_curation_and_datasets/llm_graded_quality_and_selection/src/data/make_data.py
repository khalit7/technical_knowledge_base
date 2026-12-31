"""Lesson 8: every number the page shows, from the runs and the selections. Writes data/lg_data.json:
  "text": the numbers written into the prose (@@key@@, filled by fill.py at build), "fig": the figures' data.
Inputs (outside the repo): the lesson's work folder $L8 (default ~/kb_data/data/l8: out/*.parquet, out/*json, w/runs/*/result.json,
logs/grade.log) and the world ($DC_WORLD: runs/first_wet_{q,r}_s{0,1}/result.json, meta/analysis.json, ids/first_wet/quality_scores).
Run with the world's venv (numpy, pandas, scipy):  python make_data.py"""
import glob, json, math, os, re
import numpy as np, pandas as pd
from scipy.stats import spearmanr

L8 = os.path.expanduser(os.environ.get("L8", "~/kb_data/data/l8")); WD = os.path.expanduser(os.environ.get("DC_WORLD", "~/kb_data/data/world"))
O = lambda *p: os.path.join(L8, "out", *p)
H = os.path.dirname(os.path.abspath(__file__))
T, F = {}, {}                     # prose numbers, figure data
fmt = lambda x, d=0: f"{x:,.{d}f}"
pct = lambda x, d=1: f"{100 * x:.{d}f}%"
mt = lambda n: f"{n / 1e6:.1f}M"

# ---------------- the pool and the selections ----------------
pool = pd.read_parquet(O("pool.parquet"), columns=["doc", "tokens"])
GOAL = 53_585_223
T.update(pool_pages=fmt(len(pool)), pool_tok=mt(pool.tokens.sum()), goal_tok=mt(GOAL), goal_tok_exact=fmt(GOAL),
         keep_share=pct(GOAL / pool.tokens.sum()), epochs=f"{159973376 / GOAL:.2f}")
import pyarrow.parquet as pq
kept = {"fasttext": set(pq.read_table(os.path.join(WD, "ids/first_wet/quality.kept.parquet")).column("doc").to_pylist())}
# the world's random control: rebuild its page list exactly as recipes.random_like does (same seed, same goal)
def random_like_docs(seed=0):
    keepm = pq.read_table(os.path.join(WD, "ids/first_wet/minhash.kept.parquet")).column("doc").to_numpy()
    tok = dict(zip(pool.doc, pool.tokens)); goal, n, out = 53585223, 0, []
    pick = set(np.random.default_rng(seed).permutation(keepm)[: int(len(keepm) * 0.6)].tolist())
    for d in np.random.default_rng(seed).permutation(keepm):
        if n >= goal: break
        if d in pick: n += tok[d]; out.append(int(d))
    return set(out), n
kept["random"], rtok = random_like_docs()
assert rtok == 53586515, rtok          # = the world's tok/first_wet_r size: same pages
names = {"l8_edu": "llm", "l8_ppl_low": "ppl_low", "l8_ppl_mid": "ppl_mid", "l8_ppl_high": "ppl_high", "l8_dsir": "dsir"}
for f, k in names.items():
    if os.path.exists(O(f"sel_{f}.parquet")): kept[k] = set(pq.read_table(O(f"sel_{f}.parquet")).column("doc").to_pylist())
tokmap = pool.set_index("doc").tokens
sel = {}
for k, s in kept.items():
    t = tokmap.loc[sorted(s)]
    sel[k] = dict(pages=len(s), tokens=int(t.sum()), median_tokens=int(t.median()), share_pages=len(s) / len(pool))
    T[f"{k}_pages"] = fmt(len(s)); T[f"{k}_med"] = fmt(int(t.median()))
T.update(q_pages=T["fasttext_pages"], r_pages=T["random_pages"], pool_med=fmt(int(pool.tokens.median())))
if "dsir" in sel: T["dsir_pages"] = T["dsir_pages"]
jac = lambda a, b: len(a & b) / len(a | b)
F["pool_pages"] = len(pool)
F["overlap"] = {a: {b: round(jac(kept[a], kept[b]), 3) for b in kept} for a in kept}
F["sel"] = sel

# ---------------- what each kept set holds, by the labeller: among its pages in the labeller's random sample, the share graded 3+,
# by tokens (as the lesson counts everything) and by pages; and for the LLM-graded row, the same on the student's held-out pages only ----------------
_g = pd.concat([pd.read_parquet(p, columns=["doc", "score"]) for p in sorted(glob.glob(O("grades", "*.parquet")))])
_g = _g[_g.score >= 0].reset_index(drop=True)                      # exactly student.py's table, so its split can be rebuilt
_held = set(_g.doc.values[np.random.default_rng(0).permutation(len(_g))[18000:]].tolist())   # student.py: perm[18000:] = test
_g = _g.merge(pool, on="doc")
F["pass3"] = {}
def _share(gk): return float((gk.tokens * (gk.score >= 3)).sum() / gk.tokens.sum()), float((gk.score >= 3).mean())
for k, s_ in kept.items():
    gk = _g[_g.doc.isin(s_)]; st, sp = _share(gk)
    F["pass3"][k] = dict(n=int(len(gk)), tok=st, pages=sp)
    T[f"pass3_{k}"] = pct(st, 0); T[f"pass3p_{k}"] = pct(sp, 0); T[f"pass3n_{k}"] = fmt(len(gk))
st, sp = _share(_g); T["pass3_pool"] = pct(st, 0); T["pass3p_pool"] = pct(sp, 1)
if "llm" in kept:
    gh = _g[_g.doc.isin(kept["llm"]) & _g.doc.isin(_held)]
    T["pass3_llm_held"] = pct(float((gh.score >= 3).mean()), 0); T["pass3n_llm_held"] = fmt(len(gh))
    T["pass3n_llm_train"] = fmt(int(_g.doc.isin(kept["llm"]).sum() - len(gh)))
# ---------------- the student's own cut: pages (and tokens) it predicts at 2.5 or more, i.e. rounded grade 3+ (FineWeb-Edu's rule) ----------------
_s = pool.merge(pd.read_parquet(O("student.parquet")), on="doc")
T["stu_pass_p"] = pct(float((_s.edu_student >= 2.5).mean())); T["stu_pass_tok"] = pct(float(_s.tokens[_s.edu_student >= 2.5].sum() / _s.tokens.sum()))
T["llm_share_p"] = pct(len(kept["llm"]) / len(pool)) if "llm" in kept else ""

# ---------------- DSIR: how much the Gumbel noise changes the pick (the same budget filled by log weight alone) ----------------
if "dsir" in kept:
    _d = pool.merge(pd.read_parquet(O("dsir.parquet"), columns=["doc", "logw", "words", "eligible"]), on="doc")
    _k = np.where(_d.eligible.values, -_d.logw.values, np.inf)
    _d = _d.iloc[np.lexsort((_d.doc.values, _k))]
    _n = int(np.searchsorted(_d.tokens.cumsum().values, GOAL) + 1)
    _plain = set(_d.doc.values[:_n].tolist())
    T["dsir_gumbel_diff"] = fmt(len(kept["dsir"] - _plain)); T["dsir_gumbel_diff_p"] = pct(len(kept["dsir"] - _plain) / len(kept["dsir"]), 1)
    T["dsir_logw_sd"] = fmt(float(_d.logw[_d.eligible].std()))
    _e = _d[_d.eligible]; T["dsir_per_word"] = f"{float((_e.logw / _e.words).median()):.2f}"
    T["dsir_neg_share"] = pct(float((_e.logw < 0).mean()), 0)
    # how close DSIR's kept pages sit to its 100-word floor, against random pages and the pool (DSIR's own word count)
    _w = _d.set_index("doc").words
    for _k in ("dsir", "random"):
        _x = _w.loc[sorted(kept[_k])]
        T[f"w_{_k}_med"] = fmt(int(_x.median())); T[f"w_{_k}_u150"] = pct(float((_x < 150).mean()), 0); T[f"w_{_k}_u200"] = pct(float((_x < 200).mean()), 0)
    _x = _w.loc[sorted(kept["dsir"])]; T["w_dsir_q10"] = fmt(int(_x.quantile(0.1))); T["w_dsir_q25"] = fmt(int(_x.quantile(0.25)))
    _p = _w[_d.set_index("doc").eligible]; T["w_pool_u150_elig"] = pct(float((_p < 150).mean()), 0)

# ---------------- runs ----------------
TESTS = [("hellaswag", "HellaSwag"), ("arc_easy", "ARC-Easy"), ("piqa", "PIQA"), ("sciq", "SciQ")]
MEAS = ["bpb_c4_domains"] + [t + "_acc" for t, _ in TESTS] + ["bpb_wikipedia", "bpb_fineweb_edu"] + [t + "_pc" for t, _ in TESTS]
chance = json.load(open(os.path.join(WD, "meta/analysis.json")))["chance"]
def runs(prefix, root):
    """seeds 0 to 2; a seed missing under root is looked for in lesson 8's overlay (the third random seed was trained there)"""
    rs = []
    for s in (0, 1, 2):
        for r in (root, os.path.join(L8, "w")):
            f = os.path.join(r, "runs", f"{prefix}_s{s}", "result.json")
            if os.path.exists(f): rs.append(json.load(open(f))); break
    return rs
R = {"random": runs("first_wet_r", WD), "fasttext": runs("first_wet_q", WD)}
for f, k in names.items():
    R[k] = runs(f, os.path.join(L8, "w"))
rows = {}
for k, rs in R.items():
    if not rs: continue
    v = {m: [r["final"][m] for r in rs] for m in MEAS}
    rows[k] = dict(seeds=len(rs), epochs=rs[0]["epochs"], recipe_tokens=rs[0]["recipe_tokens"], tokens=rs[0]["tokens"],
                   vals=v, mean={m: float(np.mean(x)) for m, x in v.items()},
                   sd={m: (float(np.std(x, ddof=1)) if len(x) > 1 else None) for m, x in v.items()},
                   curve=[[e["tokens"], e["bpb_c4_domains"]] for e in rs[0]["evals"]])
# noise floor (course rule, 2026-12-28 evening): a verdict's spread is the pooled spread of the two recipes, never smaller than
# the course's reference seed spread for that measure, from the world's three FineWeb runs (fineweb_s0..s2)
FW = [json.load(open(os.path.join(WD, "runs", f"fineweb_s{i}", "result.json")))["final"] for i in range(3)]
FLOOR = {m: float(np.std([r[m] for r in FW], ddof=1)) for m in MEAS}
for m, v in {"bpb_c4_domains": 0.0114, "hellaswag_acc": 0.0015, "arc_easy_acc": 0.0041, "piqa_acc": 0.0033, "sciq_acc": 0.0053}.items():
    assert abs(FLOOR[m] - v) < 0.00006, (m, FLOOR[m], v)
F["floor"] = FLOOR
def verdict(a, b, m):
    """a minus b on measure m, in pooled spreads (each row's own seeds); None if either row has one seed."""
    A, B = rows[a], rows[b]
    if A["seeds"] < 2 or B["seeds"] < 2: return None
    na, nb = A["seeds"], B["seeds"]
    pooled = math.sqrt(((na - 1) * A["sd"][m] ** 2 + (nb - 1) * B["sd"][m] ** 2) / (na + nb - 2))
    gap = A["mean"][m] - B["mean"][m]; used = max(pooled, FLOOR[m])
    return dict(gap=gap, pooled=pooled, floor=FLOOR[m], used=used, floored=pooled < FLOOR[m], spreads=gap / used)
cmp = {k: {m: verdict(k, "random", m) for m in MEAS} for k in rows if k != "random"}
F["rows"] = rows; F["cmp"] = cmp; F["chance"] = {t: chance[t] for t, _ in TESTS}
if rows:
    T.update(q_c4=f"{rows['fasttext']['mean']['bpb_c4_domains']:.3f}", r_c4=f"{rows['random']['mean']['bpb_c4_domains']:.3f}",
             q_arc=f"{rows['fasttext']['mean']['arc_easy_acc']:.3f}", r_arc=f"{rows['random']['mean']['arc_easy_acc']:.3f}")

# ---------------- the contest's numbers for the prose: m_<row>_<measure> (mean), v_<row>_<measure> (gap in spreads, spread used) ----------------
SH = {"bpb_c4_domains": "c4", "hellaswag_acc": "hs", "arc_easy_acc": "arc", "piqa_acc": "piqa", "sciq_acc": "sciq", "bpb_wikipedia": "wiki", "bpb_fineweb_edu": "edu"}
for k, r in rows.items():
    for m, sh in SH.items():
        T[f"m_{k}_{sh}"] = f"{r['mean'][m]:.3f}"
        _v = [f"{x:.3f}" for x in r["vals"][m]]; T[f"s_{k}_{sh}"] = ", ".join(_v[:-1]) + " and " + _v[-1]
        c = cmp.get(k, {}).get(m)
        if c: T[f"v_{k}_{sh}"] = f"{abs(c['spreads']):.1f} spreads, one spread {c['used']:.4f}"
        if c: T[f"u_{k}_{sh}"] = f"{c['used']:.4f}"
# one line per selector over the five main measures, for the prose: value, then the verdict with the gap in spreads
LBL = [("bpb_c4_domains", "C4", -1), ("hellaswag_acc", "HellaSwag", 1), ("arc_easy_acc", "ARC-Easy", 1), ("piqa_acc", "PIQA", 1), ("sciq_acc", "SciQ", 1)]
for k in rows:
    if k == "random": T["line_random"] = "; ".join(f"{n} {rows[k]['mean'][m]:.3f}" for m, n, _ in LBL); continue
    parts = []
    for m, n, good in LBL:
        c = cmp[k][m]; x = c["spreads"] * good
        v = "better" if x >= 3 else "worse" if x <= -3 else "cannot tell"
        parts.append(f"{n} {rows[k]['mean'][m]:.3f}, {v} ({abs(c['spreads']):.1f} spreads)")
    T[f"line_{k}"] = "; ".join(parts)
# the LLM-graded row against fastText's directly (same rule: pooled spread, never below the floor)
if "llm" in rows and "fasttext" in rows:
    for m, sh in SH.items():
        c = verdict("llm", "fasttext", m); F.setdefault("llm_vs_ft", {})[m] = c
        T[f"lf_{sh}"] = f"{abs(c['spreads']):.1f} spreads, one spread {c['used']:.4f}"; T[f"lfg_{sh}"] = f"{abs(c['gap']):.3f}"
# the accuracy gains that were called (3 spreads or more), as a range for the prose
_g = [round(rows[k]["mean"][t + "_acc"], 3) - round(rows["random"]["mean"][t + "_acc"], 3)   # from the means as the page shows them
      for k in cmp for t, _ in TESTS if cmp[k][t + "_acc"]["spreads"] >= 3]
if _g: T["gain_range"] = f"{min(_g):.3f} to {max(_g):.3f}"; T["n_gains"] = str(len(_g))
T["seeds_note"] = ", ".join(f"{n} {rows[k]['seeds']}" for k, n in [("random", "random pages"), ("llm", "LLM-graded")] if k in rows)

if rows:   # how far the probabilities of the right answer sit above chance, over all rows
    for t, _ in TESTS:
        d = [rows[k]["mean"][t + "_pc"] - chance[t] for k in rows]
        T[f"pcd_{t}"] = f"{min(d):.3f} to {max(d):.3f}"

# ---------------- labeller ----------------
gf = sorted(glob.glob(O("grades", "*.parquet")))
if gf:
    g = pd.concat([pd.read_parquet(f) for f in gf]).reset_index(drop=True)
    ok = g[g.score >= 0]
    T.update(n_graded=fmt(len(g)), n_unparsed=fmt(int((g.score < 0).sum())), n_parsed=fmt(len(ok)))
    cnt = {str(s): int((ok.score == s).sum()) for s in range(6)}
    F["grade_counts"] = cnt
    for s in range(6): T[f"g{s}"] = fmt(cnt[str(s)]); T[f"g{s}p"] = pct(cnt[str(s)] / len(ok))
    T["g3up"] = pct((ok.score >= 3).mean())
    log = open(os.path.join(L8, "logs", "grade.log")).read()
    ch = re.findall(r"chunk (\d+): (\d+)s, unparsed \d+, in (\d+) out (\d+)", log)
    ch = list({c[0]: c for c in ch}.values())            # one line per chunk (the last if a chunk was redone)
    secs = [int(c[1]) for c in ch]
    if secs:
        T["reply_tok"] = fmt(sum(int(c[3]) for c in ch) / (1000 * len(ch))); T["grade_hours"] = f"{sum(secs) / 3600:.1f}"
        T["grade_in_tok"] = fmt(sum(int(c[2]) for c in ch) / (1000 * len(ch)))
        T["grade_rate"] = fmt(round(1000 * len(secs) / sum(secs) * 3600, -2))
        T["grade_hours_pool"] = f"{len(pool) / (1000 * len(secs) / sum(secs) * 3600):.1f}"
if os.path.exists(O("student_meta.json")):
    sm = json.load(open(O("student_meta.json"))); F["student"] = sm
    T.update(st_train=fmt(sm["train"]), st_val=fmt(sm["val"]), st_test=fmt(sm["test"]), st_f1=pct(sm["test_f1_pos"], 0),
             st_f1m=pct(sm["test_f1_macro"], 0), st_prec=pct(sm["test_precision"], 0), st_rec=pct(sm["test_recall"], 0),
             st_sp=f"{sm['test_spearman']:.2f}", st_exact=pct(sm["test_exact"], 0), st_w1=pct(sm["test_within1"], 0),
             st_ep=str(sm["best_epoch"]), sp_st_fw=f"{sm['spearman_student_fineweb_edu_pool']:.2f}",
             sp_lab_fw=f"{sm['labeller_vs_fineweb_edu_spearman']:.2f}")

# ---------------- perplexity ----------------
if os.path.exists(O("ppl.parquet")):
    p = pd.read_parquet(O("ppl.parquet")).merge(pool, on="doc")
    p["ppl"] = np.exp(p.loss)
    q = p.ppl.quantile([0.1, 0.25, 0.5, 0.75, 0.9]).values
    T.update(ppl_med=f"{q[2]:.1f}", ppl_q10=f"{q[0]:.1f}", ppl_q90=f"{q[4]:.1f}")
    for k in ("ppl_low", "ppl_mid", "ppl_high"):
        if k in kept:
            s = p[p.doc.isin(kept[k])].ppl; T[f"{k}_lo"] = f"{s.min():.1f}"; T[f"{k}_hi"] = f"{s.max():.1f}"
            F.setdefault("ppl_bands", {})[k] = [float(s.min()), float(min(s.max(), 10 ** 3.6))]
    PP = [("low band", 217550), ("middle band", 12212539), ("high band", 6327247)]   # chosen by hand from examples.py ppl (no personal data)
    tx = pd.read_parquet(O("pool.parquet"), columns=["doc", "text"]).set_index("doc").text
    pmap = p.set_index("doc").ppl
    F["ppl_pages"] = [dict(band=b, ppl=float(pmap[d]), text=tx[d][:330] + " ...") for b, d in PP]
    hist, edges = np.histogram(np.log10(p.ppl), bins=60)
    F["ppl_hist"] = dict(counts=hist.tolist(), edges=[round(e, 4) for e in edges])
    if os.path.exists(O("seen.parquet")):
        s = pd.read_parquet(O("seen.parquet")).merge(p[["doc", "loss", "ppl"]], on="doc")
        inf = s[s.in_fineweb]
        a, b = inf[inf.seen].ppl.median(), inf[~inf.seen].ppl.median()
        sm = json.load(open(O("seen_meta.json"))); T.update(fw_read=fmt(sm["read_rows"]), fw_rows=fmt(sm["fineweb_rows"]))
        T.update(seen_n=fmt(int(inf.seen.sum())), unseen_n=fmt(int((~inf.seen).sum())), seen_med=f"{a:.1f}", unseen_med=f"{b:.1f}",
                 seen_rel=pct(a / b - 1), infw_n=fmt(len(inf)), notfw_med=f"{s[~s.in_fineweb].ppl.median():.1f}",
                 infw_med=f"{inf.ppl.median():.1f}")
    fwq = pd.read_parquet(os.path.join(WD, "ids/first_wet/quality_scores.parquet")).rename(columns={"score": "ft"})
    p = p.merge(fwq, on="doc")
    T["sp_ppl_ft"] = f"{spearmanr(p.loss, p.ft)[0]:.2f}"
    if os.path.exists(O("student.parquet")):
        st = pd.read_parquet(O("student.parquet")); p = p.merge(st, on="doc")
        if "llm" in kept: T["llm_cut"] = f"{st[st.doc.isin(kept['llm'])].edu_student.min():.2f}"
        T["sp_ppl_st"] = f"{spearmanr(p.loss, p.edu_student)[0]:.2f}"
    T["sp_ppl_len"] = f"{spearmanr(p.loss, p.tokens)[0]:.2f}"

# ---------------- DSIR ----------------
if os.path.exists(O("dsir.parquet")):
    dm = json.load(open(O("dsir_meta.json"))); d = pd.read_parquet(O("dsir.parquet")).merge(pool, on="doc")
    T.update(dsir_target_docs=fmt(dm["target_docs"]), dsir_target_words=f"{dm['target_words'] / 1e6:.2f}M", dsir_eligible=fmt(dm["eligible"]),
             dsir_short=fmt(dm["pool"] - dm["eligible"]), dsir_kl=f"{dm['kl_target_raw']:.3f}",
             dsir_sp_len=f"{spearmanr(d.logw, d.words)[0]:.2f}", dsir_sp_len_norm=f"{spearmanr(d.logw / d.words, d.words)[0]:.2f}")
    if "dsir" in kept:
        k = d[d.doc.isin(kept["dsir"])]
        bins = [0, 100, 200, 400, 800, 1600, 3200, 10**9]; labs = ["<100", "100", "200", "400", "800", "1.6k", "3.2k+"]
        F["dsir_len"] = dict(bins=labs, pool=(np.histogram(d.words, bins)[0] / len(d)).round(4).tolist(), kept=(np.histogram(k.words, bins)[0] / len(k)).round(4).tolist())
        T["dsir_med_words"] = fmt(int(k.words.median())); T["pool_med_words"] = fmt(int(d.words.median()))

# ---------------- DSIR worked examples (dsir_example.py) ----------------
EX = {}
for k, doc in (("a", 12622069), ("b", 12511442)):
    fn = O(f"dsir_example_{doc}.json")
    if os.path.exists(fn):
        j = json.load(open(fn)); EX[k] = j
        T[f"dx_{k}_logw"] = f"{j['logw']:.1f}".replace("-", "&minus;"); T[f"dx_{k}_pos"] = fmt(j["n_pos"])
if EX:
    sv = lambda v: (f"+{v:.2f}" if v > 0 else f"&minus;{-v:.2f}")
    it = {g: v for g, _, v in EX["a"]["first_items"]}
    T.update(dx_south=sv(it["south"]), dx_was=sv(it["was"]), dx_great=sv(it["great"]), dx_agreat=sv(it["a great"]), dx_your=sv(dict(EX["b"]["most_pool"])["your"]))
    name = EX["b"]["text"].split("\n")[0].split(" | ")[-1]   # the business's name (its title after " | "), masked in the text and in the chips
    EX["b"]["text"] = EX["b"]["text"].replace(name, "[agency]"); nw = set(name.lower().split())
    def mask_gram(g):
        w = ["[agency]" if t in nw else t for t in g.split(" ")]
        return " ".join(w)
    for key in ("first_items", "most_target", "most_pool"):
        EX["b"][key] = [[mask_gram(x[0])] + list(x[1:]) for x in EX["b"][key]]
    F["dsir_ex"] = {k: dict(words=j["words"], logw=j["logw"], first_items=j["first_items"], most_target=j["most_target"],
                            most_pool=j["most_pool"], n_items=j["n_items"], n_pos=j["n_pos"], text=j["text"][:700]) for k, j in EX.items()}

# ---------------- GPU and CPU times from the logs ----------------
sl = os.path.join(L8, "logs", "scores.log")
if os.path.exists(sl):
    for w, k in (("edu", "emb_min"), ("ppl", "ppl_min")):
        m = re.findall(rf"done {w} (\d+) s", open(sl).read())
        if m: T[k] = f"{int(m[-1]) / 60:.1f}"; T[k + "_s"] = m[-1]

# ---------------- ensemble (Nemotron-CC's rule on our pool) ----------------
if os.path.exists(O("student.parquet")) and os.path.exists(O("edu_scores.parquet")):
    e = pool[["doc"]].merge(pd.read_parquet(os.path.join(WD, "ids/first_wet/quality_scores.parquet")).rename(columns={"score": "ft"}), on="doc")
    e = e.merge(pd.read_parquet(O("student.parquet")), on="doc").merge(pd.read_parquet(O("edu_scores.parquet")), on="doc")
    def bucket(x):            # 20 rank buckets of 5% of pages each: 0 lowest, 19 highest (ties broken by doc id order)
        r = pd.Series(x).rank(method="first").values - 1
        return np.minimum(19, (r * 20 // len(r)).astype(int))
    B = {c: bucket(e[c].values) for c in ("ft", "edu_student", "edu_fw")}
    mx = np.maximum.reduce([B["ft"], B["edu_student"], B["edu_fw"]])
    lev = np.select([mx == 19, mx == 18, mx >= 12, mx >= 7], ["high", "medium-high", "medium", "medium-low"], "low")
    lv = {l: int((lev == l).sum()) for l in ["high", "medium-high", "medium", "medium-low", "low"]}
    top = {c: set(e.doc[B[c] == 19]) for c in B}
    union = top["ft"] | top["edu_student"] | top["edu_fw"]; all3 = top["ft"] & top["edu_student"] & top["edu_fw"]
    F["ens"] = dict(levels=lv, top5={c: len(s) for c, s in top.items()}, union=len(union), all3=len(all3),
                    pairs={"ft_student": len(top["ft"] & top["edu_student"]), "ft_fw": len(top["ft"] & top["edu_fw"]),
                           "student_fw": len(top["edu_student"] & top["edu_fw"])},
                    argmax={c: int(((B[c] == mx) & (lev == "high")).sum()) for c in B},
                    spearman={"ft_student": float(spearmanr(e.ft, e.edu_student)[0]), "ft_fw": float(spearmanr(e.ft, e.edu_fw)[0]),
                              "student_fw": float(spearmanr(e.edu_student, e.edu_fw)[0])})
    for l, n in lv.items(): T["lev_" + l.replace("-", "_")] = fmt(n); T["lev_" + l.replace("-", "_") + "_p"] = pct(n / len(e))
    T.update(top5_n=fmt(len(top["ft"])), ens_union=fmt(len(union)), ens_all3=fmt(len(all3)), ens_all3_p=pct(len(all3) / len(union)),
             ens_sp_ft_st=f"{F['ens']['spearman']['ft_student']:.2f}", ens_sp_st_fw=f"{F['ens']['spearman']['student_fw']:.2f}",
             ens_sp_ft_fw=f"{F['ens']['spearman']['ft_fw']:.2f}")

# ---------------- the opening's two pages (chosen by hand from examples.py open; company name masked) ----------------
if all(k in kept for k in ("llm", "ppl_low", "dsir")) and os.path.exists(O("student.parquet")):
    tx = pd.read_parquet(O("pool.parquet"), columns=["doc", "text", "tokens"]).set_index("doc")
    stm = pd.read_parquet(O("student.parquet")).set_index("doc").edu_student; pm = np.exp(pd.read_parquet(O("ppl.parquet")).set_index("doc").loss)
    ftm = pd.read_parquet(os.path.join(WD, "ids/first_wet/quality_scores.parquet")).set_index("doc").score
    OP = [("A sports coaching page", 12707940, False), ("A company blog post", 710314, True)]   # True: mask the company (its title after " | ")
    F["open"] = []
    for title, d, mask in OP:
        t = tx.text[d]
        if mask: t = t.replace(t.split("\n")[0].split(" | ")[-1], "[company]")
        F["open"].append(dict(title=title, tokens=int(tx.tokens[d]), text=t[:420] + " ...", marks=[
            ["fastText top 10%", f"score {ftm[d]:.3f}", d in kept["fasttext"]],
            ["LLM-graded", f"grade {stm[d]:.1f}", d in kept["llm"]],
            ["perplexity, low", f"perplexity {pm[d]:.1f}", d in kept["ppl_low"]],
            ["DSIR", "kept" if d in kept["dsir"] else "not drawn", d in kept["dsir"]]]))

# ---------------- derived prose numbers ----------------
ov = F["overlap"]; pc = lambda x: f"{100 * x:.0f}%"
if "llm" in ov:
    T.update(j_ft_llm=pc(ov["fasttext"]["llm"]), j_ft_low=pc(ov["fasttext"].get("ppl_low", 0)), j_llm_dsir=pc(ov["llm"].get("dsir", 0)),
             ppl_low_fasttext=pc(ov["fasttext"].get("ppl_low", 0)),
             j_rand_min=pc(min(v for k, v in ov["random"].items() if k != "random")), j_rand_max=pc(max(v for k, v in ov["random"].items() if k != "random")))
if "seen_rel" in T: T["seen_rel_abs"] = T["seen_rel"].lstrip("-")
if "ens" in F: T.update(pair_st_fw=fmt(F["ens"]["pairs"]["student_fw"]), pair_ft_st=fmt(F["ens"]["pairs"]["ft_student"]))

json.dump(dict(text=T, fig=F), open(os.path.join(H, "lg_data.json"), "w"), indent=1, default=lambda o: int(o) if isinstance(o, np.integer) else float(o))
print(len(T), "text keys;", sorted(F))
