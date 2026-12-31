"""Lesson 7's page data: reads the lesson's outputs (the work folder ~/kb_data/data/l7/out, made by src/runs/s1 to s6),
the world's runs (~/kb_data/data/world/runs) and the lesson's runs (~/kb_data/data/l7/w/runs), and writes
lesson/l7_data.json (every number the page prints) and parts/22_js_ql_data.js (window.QL7, the figures' data).
Runs not finished yet are written as null and the page shows them as pending.
usage: (world venv) python -B lesson/make_data.py"""
import os, json, math
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__))
L7 = os.path.expanduser("~/kb_data/data/l7"); OUT = f"{L7}/out"
WR = os.path.expanduser("~/kb_data/data/world/runs"); LR = f"{L7}/w/runs"
J = lambda p: json.load(open(p))
M = ["bpb_c4_domains", "bpb_wikipedia", "bpb_fineweb_edu", "hellaswag_acc", "arc_easy_acc", "piqa_acc", "sciq_acc"]
CHANCE = {"hellaswag_acc": 0.25, "arc_easy_acc": 0.25, "piqa_acc": 0.5, "sciq_acc": 0.25,
          "hellaswag_pc": 0.25, "arc_easy_pc": 0.25, "piqa_pc": 0.5, "sciq_pc": 0.25}
PC = ["hellaswag_pc", "arc_easy_pc", "piqa_pc", "sciq_pc"]   # probability of the right answer (secondary measure, Advanced A3)
MX = M + PC

def run(name):
    for d in (WR, LR):
        p = f"{d}/{name}/result.json"
        if os.path.exists(p):
            r = J(p); return dict(final=r["final"], epochs=r["epochs"], recipe_tokens=r["recipe_tokens"], tokens=r["tokens"],
                                  curve=[[e["tokens"], e["bpb_c4_domains"]] for e in r["evals"]])
    return None

RUNS = {}
for rec, seeds in (("first_wet", 2), ("first_wet_q", 2), ("first_wet_r", 2), ("l7_wiki", 2), ("l7_ohe", 2), ("l7_dclm30", 1), ("l7_rand30", 1)):
    RUNS[rec] = [run(f"{rec}_s{s}") for s in range(seeds)]

# NOISE FLOOR (the course's rule): a verdict's spread is the pooled spread of the two recipes, never smaller than FineWeb's
# three-seed spread for that measure (world runs fineweb_s0..s2); the held-out OH-2.5 + ELI5 set has no floor (not measured there)
FW = [J(f"{WR}/fineweb_s{s}/result.json")["final"] for s in range(3)]
FLOOR = {m: float(np.std([r[m] for r in FW], ddof=1)) for m in MX}
for m, v in {"bpb_c4_domains": 0.0114, "bpb_wikipedia": 0.0139, "bpb_fineweb_edu": 0.0102, "hellaswag_acc": 0.0015,
             "arc_easy_acc": 0.0041, "piqa_acc": 0.0033, "sciq_acc": 0.0053}.items():
    assert abs(FLOOR[m] - v) < 0.00006, (m, FLOOR[m], v)

def cmp(a, b, metrics=MX):
    """Mean difference a - b in pooled seed spreads (each recipe's own seeds), never below the course's noise floor."""
    ra, rb = [r for r in RUNS[a] if r], [r for r in RUNS[b] if r]
    if len(ra) < 2 or len(rb) < 2: return None
    out = {}
    for m in metrics:
        va = np.array([r["final"][m] for r in ra]); vb = np.array([r["final"][m] for r in rb])
        sa, sb = float(va.std(ddof=1)), float(vb.std(ddof=1))
        sp = math.sqrt(((len(va) - 1) * sa ** 2 + (len(vb) - 1) * sb ** 2) / (len(va) + len(vb) - 2))
        sp_raw = sp; sp = max(sp, FLOOR.get(m, 0.0))
        d = float(va.mean() - vb.mean()); g = d / sp if sp > 0 else float("inf")
        better = (d < 0) if m.startswith("bpb") else (d > 0)
        out[m] = dict(a=va.tolist(), b=vb.tolist(), mean_a=float(va.mean()), mean_b=float(vb.mean()), diff=d, sd_pooled_raw=sp_raw, floor=FLOOR.get(m), sd_used=sp, sd_pooled=sp, gap=g,
                      verdict=("cannot tell" if abs(g) < 3 else ("better" if better else "worse")))
    return out

C = {"q_vs_r": cmp("first_wet_q", "first_wet_r"), "wiki_vs_r": cmp("l7_wiki", "first_wet_r"), "ohe_vs_r": cmp("l7_ohe", "first_wet_r"),
     "wiki_vs_q": cmp("l7_wiki", "first_wet_q"), "ohe_vs_q": cmp("l7_ohe", "first_wet_q"), "wiki_vs_ohe": cmp("l7_wiki", "l7_ohe"),
     "q_vs_first": cmp("first_wet_q", "first_wet"), "r_vs_first": cmp("first_wet_r", "first_wet")}
# ohe_like bits per byte exists only for the lesson's runs (the extra reference set)
OL = {rec: [r["final"].get("bpb_ohe_like") if r else None for r in RUNS[rec]] for rec in ("l7_wiki", "l7_ohe", "l7_dclm30", "l7_rand30")}
# the 10% random control rerun on 2026-12-31 in the lesson's overlay (same recipe and seeds, its C4 matches the world's run
# exactly) to measure it on ohe_like too; that set has no FineWeb floor, so its spread is the raw pooled one
RC = [J(f"{LR}/first_wet_r_s{s}/result.json")["final"] for s in range(2)]
for s_, r_ in enumerate(RC): assert abs(r_["bpb_c4_domains"] - RUNS["first_wet_r"][s_]["final"]["bpb_c4_domains"]) < 1e-6
OL["first_wet_r"] = [r_["bpb_ohe_like"] for r_ in RC]
for s_, r_ in enumerate(RC): RUNS["first_wet_r"][s_]["final"]["bpb_ohe_like"] = r_["bpb_ohe_like"]
def cmp_ol(a):
    va, vb = np.array(OL[a]), np.array(OL["first_wet_r"])
    sp_raw = math.sqrt((va.std(ddof=1) ** 2 + vb.std(ddof=1) ** 2) / 2); sp = max(sp_raw, FLOOR["bpb_fineweb_edu"]); d = float(va.mean() - vb.mean())  # floor: FineWeb-Edu bpb, the nearest held-out bpb measure
    return dict(a=va.tolist(), b=vb.tolist(), mean_a=float(va.mean()), mean_b=float(vb.mean()), diff=d, sd_pooled_raw=sp_raw, floor=FLOOR["bpb_fineweb_edu"],
                sd_used=sp, gap=d / sp, verdict=("cannot tell" if abs(d / sp) < 3 else ("better" if d < 0 else "worse")))
C["ohe_vs_r_ol"] = {"bpb_ohe_like": cmp_ol("l7_ohe")}; C["wiki_vs_r_ol"] = {"bpb_ohe_like": cmp_ol("l7_wiki")}
print("ohe_like vs control:", {k: (round(C[k]["bpb_ohe_like"]["diff"], 4), round(C[k]["bpb_ohe_like"]["sd_used"], 4), round(C[k]["bpb_ohe_like"]["gap"], 1), C[k]["bpb_ohe_like"]["verdict"]) for k in ("ohe_vs_r_ol", "wiki_vs_r_ol")})

info = dict(pool=J(f"{OUT}/pool_info.json"), train=J(f"{OUT}/train_info.json"), recipes=J(f"{OUT}/recipes.json"),
            analysis=J(f"{OUT}/analysis.json"), checks={m: J(f"{OUT}/check_{m}.json") for m in ("dclm", "ohe", "wiki")})
VOC = {}
ND = lambda w: w.replace("\u2014", "U+2014")   # the long dash is written by its code point: the knowledge base has no em-dash character
for m in ("dclm", "ohe", "wiki"):
    v = J(f"{OUT}/vocab_{m}.json")
    VOC[m] = dict(top=[[ND(w), round(s, 1), c] for w, s, c in v["top_words"][:14]], bot=[[ND(w), round(s, 1), c] for w, s, c in v["bottom_words"][:14]],
                  topb=[[ND(w), round(s, 1), c] for w, s, c in v["top_bigrams"][:8]], botb=[[ND(w), round(s, 1), c] for w, s, c in v["bottom_bigrams"][:8]],
                  nwords=v["nwords"], n_common=v["n_common_words"], eos=next((round(s, 1) for w, s, c in v["top_words"] + v["bottom_words"] if w == "</s>"), None))

# the worked page: DCLM's classifier on doc 6800454 (and ours and Wikipedia's totals)
PG = {}
for m in ("dclm", "ohe", "wiki"):
    d = J(f"{OUT}/page_{m}_6800454.json")
    toks = d["tokens"]; names = d["names"]; push = d["push"]
    tokp = [0.0] * len(toks); inv = [True] * len(toks)
    wi = 0; words_in = []
    # word features come in token order (only in-vocabulary tokens), then the bigrams in order (pair i, i+1)
    k = 0
    vocab_tok = []
    for i, t in enumerate(toks):
        if k < len(names) and names[k][0] == "w" and names[k][1] == t:
            tokp[i] += push[k]; vocab_tok.append(True); k += 1
        else: vocab_tok.append(False)
    bstart = k; nb = len(names) - bstart
    assert nb == len(toks) - 1, (m, nb, len(toks))
    for j in range(nb):
        tokp[j] += push[bstart + j] / 2; tokp[j + 1] += push[bstart + j] / 2
    wsum = float(sum(push[:bstart])); bsum = float(sum(push[bstart:]))
    PG[m] = dict(n=d["n"], words=bstart, bigrams=nb, tokens=len(toks), word_sum=wsum, bigram_sum=bsum, logit=d["logit"], p=d["p"], p_fasttext=d["p_fasttext"],
                 unknown=[t for t, v in zip(toks, vocab_tok) if not v],
                 top_words=sorted([[names[i][1], push[i]] for i in range(bstart)], key=lambda x: -x[1])[:6],
                 bot_words=sorted([[names[i][1], push[i]] for i in range(bstart)], key=lambda x: x[1])[:6],
                 top_bigrams=sorted([[names[i][1], push[i]] for i in range(bstart, len(names))], key=lambda x: -x[1])[:5],
                 bot_bigrams=sorted([[names[i][1], push[i]] for i in range(bstart, len(names))], key=lambda x: x[1])[:5])
    if m == "dclm":
        PG[m]["toks"] = toks; PG[m]["tokp"] = [round(x, 1) for x in tokp]; PG[m]["inv"] = vocab_tok
        PG[m]["wpush"] = [round(push[i], 1) for i in range(bstart)]; PG[m]["bpush"] = [round(push[i], 1) for i in range(bstart, len(names))]
assert abs((PG["dclm"]["word_sum"] + PG["dclm"]["bigram_sum"]) / PG["dclm"]["n"] - PG["dclm"]["logit"]) < 1e-9

DATA = dict(runs={k: [None if r is None else dict(final={m: r["final"][m] for m in MX + (["bpb_ohe_like"] if "bpb_ohe_like" in r["final"] else [])},
                                                 epochs=r["epochs"], recipe_tokens=r["recipe_tokens"], curve=r["curve"]) for r in v] for k, v in RUNS.items()},
            cmp=C, ohe_like=OL, chance=CHANCE, vocab=VOC, page=PG, **info)
json.dump(DATA, open(f"{HERE}/l7_data.json", "w"), indent=1)
# the figures' data (a subset)
JS = dict(hist=info["analysis"]["hist_log10"], cut10=info["analysis"]["top10_cut"], pg=PG["dclm"], voc=VOC, tld=info["analysis"]["tld"],
          runs={k: [None if r is None else {m: round(r["final"][m], 4) for m in MX + (["bpb_ohe_like"] if "bpb_ohe_like" in r["final"] else [])} for r in v] for k, v in RUNS.items()},
          chance=CHANCE, cmp={k: (None if v is None else {m: dict(gap=round(x["gap"], 1), verdict=x["verdict"], diff=round(x["diff"], 4)) for m, x in v.items()}) for k, v in C.items()})
with open(os.path.join(HERE, "..", "parts", "22_js_ql_data.js"), "w") as f:
    f.write("// written by src/lesson/make_data.py from the lesson's outputs and the world's runs; do not edit by hand\n")
    f.write("window.QL7=" + json.dumps(JS, ensure_ascii=False, separators=(",", ":")) + ";\n")
print("runs present:", {k: sum(r is not None for r in v) for k, v in RUNS.items()})
for k, v in C.items():
    if v: print(k, {m: (round(x["diff"], 4), round(x["gap"], 1), x["verdict"]) for m, x in v.items()})

# the prose facts of section 8 (filled by build.sh); a run not finished yet reads "pending"
def seeds(rec, m, nd=3):
    v = [r["final"][m] for r in RUNS[rec] if r]
    if len(v) < len(RUNS[rec]): return "pending"
    return ", ".join(f"{x:.{nd}f}" for x in v)
def gapc(key, rec_a, rec_b):
    c = C.get(key)
    if c is not None:
        x = c["bpb_c4_domains"]; return f"{x['gap']:+.1f}, {x['verdict']}"
    a = [r for r in RUNS[rec_a] if r]; b = [r for r in RUNS[rec_b] if r]
    if a and b and len(RUNS[rec_a]) == 1:
        d = a[0]["final"]["bpb_c4_domains"] - b[0]["final"]["bpb_c4_domains"]; return f"{d:+.3f} bits per byte, {d / FLOOR['bpb_c4_domains']:.1f} floor spreads (one seed: no verdict)"
    return "pending"
def ol(rec):
    v = OL[rec]
    if any(x is None for x in v): return "pending"
    return ", ".join(f"{x:.3f}" for x in v)
F = dict(ohe_c4=seeds("l7_ohe", "bpb_c4_domains"), wiki_c4=seeds("l7_wiki", "bpb_c4_domains"), d30_c4=seeds("l7_dclm30", "bpb_c4_domains"),
         r30_c4=seeds("l7_rand30", "bpb_c4_domains"), ohe_gap=gapc("ohe_vs_r", "l7_ohe", "first_wet_r"), wiki_gap=gapc("wiki_vs_r", "l7_wiki", "first_wet_r"),
         d30_gap=gapc("d30", "l7_dclm30", "l7_rand30"), ohe_arc=seeds("l7_ohe", "arc_easy_acc"), wiki_arc=seeds("l7_wiki", "arc_easy_acc"),
         d30_arc=seeds("l7_dclm30", "arc_easy_acc"), r30_arc=seeds("l7_rand30", "arc_easy_acc"),
         ohe_ol=ol("l7_ohe"), r10_ol=ol("first_wet_r"), wiki_ol=ol("l7_wiki"), d30_ol=ol("l7_dclm30"), r30_ol=ol("l7_rand30"))
PR = os.path.join(HERE, "prose_l7.json")   # the sentences that read the runs, written by hand once they are in
pend = '<p class="ql-pend">The runs of this section are training (December 2026); their verdicts will be written here when they are in.</p>'
F.update(dict(why_verdicts=pend, why_recap="Four explanations, each tested by a run at the same compute; the results are being trained.",
              still_open="Which explanation is right is being trained."))
if os.path.exists(PR): F.update(json.load(open(PR)))
json.dump(F, open(os.path.join(HERE, "facts_l7.json"), "w"), indent=1, ensure_ascii=False)
print({k: v for k, v in F.items() if len(v) < 60})
