"""l2_numbers.py: every number lesson 2 shows, from this lesson's runs (../runs/l2_desk.json, l2_det.json, l2_detbi.json,
l2_hf.json, l2_mask.json), its exact counts (../out/l2_exact.json, l2_detok.json) and the world's numbers.json.
Writes ../out/l2.json (all values, for the checks) and ../parts/22_js_l2_data.js (window.L2, the figures' data).
Run by build.sh; CPU only. Printed values are rounded half-up with decimal.Decimal, so a rebuild prints the same digits.
"""
import json, math, os, statistics
from decimal import Decimal, ROUND_HALF_UP

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.dirname(HERE)
WORLD = os.path.abspath(os.path.join(SRC, "..", "..", "src", "world"))
N = json.load(open(os.path.join(WORLD, "numbers.json")))


def load(name, d="runs"):
    p = os.path.join(SRC, d, name)
    return json.load(open(p)) if os.path.exists(p) else None


DESK, DET, DETBI, HF, MASK = (load(f"l2_{k}.json") for k in ("desk", "det", "detbi", "hf", "mask"))
EXACT, DETOK = load("l2_exact.json", "out"), load("l2_detok.json", "out")


def nv(key):
    x = N[key]
    return x["value"] if isinstance(x, dict) and "value" in x else x


def rnd(v, d=0):
    q = Decimal(1).scaleb(-d)
    r = Decimal(repr(float(v))).quantize(q, rounding=ROUND_HALF_UP)
    return float(r) if d else int(r)


O = {"world": {"prefill_512_ms": nv("vllm.prefill_ms.p512") if "vllm.prefill_ms.p512" in N else None}}

# ---- logits: the desk's polar answer, top-20 log-probabilities per position (vLLM raw_logprobs)
pol = DESK["polar"]
O["polar"] = {"prompt_tokens": len(pol["prompt_ids"]), "answer_tokens": len(pol["ids"]), "finish": pol["finish"],
              "last_id": pol["ids"][-1]}
top1 = [max(math.exp(v) for v in d.values()) for d in pol["top20"]]
O["polar"]["top1_over_0.99"] = sum(1 for p in top1 if p > 0.99)
O["polar"]["top1_under_0.5"] = sum(1 for p in top1 if p < 0.5)


def desk_top(t, k=8):
    return sorted(([s, math.exp(v)] for s, v in pol["top20"][t].items()), key=lambda x: -x[1])[:k]


O["desk_top"] = {str(t): desk_top(t) for t in (0, 24, 145, 149)}

# ---- seeds
sd = DESK["seeds"]
O["seeds"] = {"seeded_identical": len({x["text"] for x in sd["seed1234"]}) == 1,
              "noseed_distinct": len({x["text"] for x in sd["noseed"]}),
              "seeded_text": sd["seed1234"][0]["text"], "noseed_texts": [x["text"] for x in sd["noseed"]],
              "greedy_text_40": None}
def first_diff(ids, ref):   # 1-based token number where a sampled answer first leaves greedy's
    return next((i + 1 for i, (x, y) in enumerate(zip(ids, ref)) if x != y), None)
O["seeds"]["noseed_first_diff"] = [first_diff(x["ids"], pol["ids"]) for x in sd["noseed"]]
O["seeds"]["seeded_first_diff"] = [first_diff(x["ids"], pol["ids"]) for x in sd["seed1234"]]

# ---- stops
O["stops"] = {k: {"finish": v["finish"], "stop_reason": v["stop_reason"], "tokens": len(v["ids"]), "text_end": v["text"][-40:]}
              for k, v in DESK["stops"].items()}

# ---- sampler cost (time per output token, ms; output tokens per second)
cost = {}
for k, v in DESK["cost"].items():
    cost[k] = {u: {"tpot": x["tpot_ms"]["median"], "spread": x["tpot_ms"]["spread"], "tok_s": x["out_tok_s"]["median"]}
               for u, x in v.items()}
O["cost"] = cost
O["cost_delta"] = {u: {k: cost[k][u]["tpot"] - cost["greedy"][u]["tpot"] for k in cost} for u in ("c1", "c64")}
O["cost_delta_pct"] = {u: {k: 100 * (cost[k][u]["tpot"] / cost["greedy"][u]["tpot"] - 1) for k in cost} for u in ("c1", "c64")}

# ---- grammar: the extraction, the mask walk, the cost
ex = DESK["extract"]
O["extract"] = {"free": ex["runs"]["free"]["text"], "schema": ex["runs"]["schema"]["text"],
                "free_first": desk_top_free if (desk_top_free := sorted(([s, math.exp(v)] for s, v in ex["runs"]["free"]["top20"][0].items()),
                                                                     key=lambda x: -x[1])[:4]) else None}
gc = {k: {u: {"tpot": x["tpot_ms"]["median"], "spread": x["tpot_ms"]["spread"], "len": x["out_len_mean"]["median"]}
          for u, x in v.items()} for k, v in DESK["grammar_cost"].items()}
O["grammar_cost"] = gc
O["grammar_delta"] = {u: gc["schema"][u]["tpot"] - gc["free"][u]["tpot"] for u in ("c1", "c64")}
O["compile"] = DESK["compile"]
if MASK:
    st = MASK["steps"]
    O["mask"] = {"compile_ms": MASK["compile_ms"], "steps": len(st), "vocab_rows": MASK["xgrammar_tokenizer_rows"],
                 "special_removed": MASK["special_tokens_removed"],
                 "allowed": [s["allowed"] for s in st], "pieces": [s["piece"] for s in st],
                 "fill_us": [s["fill_us"] for s in st], "fill_us_max": max(s["fill_us"] for s in st),
                 "fill_us_min": min(s["fill_us"] for s in st),
                 "fill_us_median": statistics.median(s["fill_us"] for s in st),
                 "fill_us_sum": sum(s["fill_us"] for s in st)}

# ---- determinism
if DET:
    c = DET["compare"]
    # first differences: l2_runs.py counts from 0, the page counts tokens from 1 (hence + 1)
    O["det"] = {k: {"answers_differing": v["answers_differing"], "tokens_ref": v["tokens_ref"],
                    "positions_differing": v["positions_differing"],
                    "first": [None if r["first_diff"] is None else r["first_diff"] + 1 for r in v["rows"]], "gap": [r["ref_top1_top2_gap_at_first_diff"] for r in v["rows"]]}
                for k, v in c.items()}
    a, b = DET["runs"]["batch64_1"]["answers"], DET["runs"]["batch64_2"]["answers"]
    O["det"]["b64_1_vs_2"] = sum(1 for x, y in zip(a, b) if x["ids"] != y["ids"])
    gaps = [g for k in ("together16", "batch64_1", "batch64_2") for g in O["det"][k]["gap"] if g is not None]
    O["det"]["gaps_all"] = gaps
    O["det"]["gap_max"] = max(gaps)
    O["det"]["gap_zero"] = sum(1 for g in gaps if g == 0)
    O["det"]["firsts_all"] = [f for k in ("together16", "batch64_1", "batch64_2") for f in O["det"][k]["first"] if f is not None]
    O["det"]["tpot"] = {k: v["summary"]["tpot_ms_median"] for k, v in DET["runs"].items()}
    # section 9's worked flip: the polar-bear question (chat-000), the first run among 64 against the first run alone, at its
    # first difference; the token identities and the third token come from the desk's polar run (the same answer, top 20)
    fa, fb = DET["runs"]["alone_1"]["answers"][0], DET["runs"]["batch64_1"]["answers"][0]
    fp = next(i for i, (x, y) in enumerate(zip(fa["ids"], fb["ids"])) if x != y)
    top = sorted(DESK["polar"]["top20"][fp].items(), key=lambda kv: -kv[1])
    assert DESK["polar"]["ids"][:len(fa["ids"])] == fa["ids"]
    O["det"]["flip"] = {"token": fp + 1, "alone_ids": [fa["ids"][fp], fb["ids"][fp]], "alone_top3": top[:3],
                        "alone_lp": fa["top2_at_first_diffs"][str(fp)], "b64_lp": fb["top2_at_first_diffs"][str(fp)]}
if DETBI:
    O["detbi"] = {"error": DETBI.get("error"), "compare": {k: {"answers_differing": v["answers_differing"],
                                                                "tokens_ref": v["tokens_ref"]} for k, v in DETBI.get("compare", {}).items()},
                  "cost": {u: x["tpot_ms"]["median"] for u, x in DETBI.get("cost", {}).items()}}
if HF:
    O["hf"] = {k: HF[k] for k in HF if k not in ("environment",)}
if EXACT:
    O["exact"] = EXACT
if DETOK:
    O["detok"] = DETOK

json.dump(O, open(os.path.join(SRC, "out", "l2.json"), "w"), indent=1, default=float, ensure_ascii=False)

# ---- figure data (rounded to what the figures print)
L2 = {"desk_top": {k: [[s, rnd(p, 4)] for s, p in v] for k, v in O["desk_top"].items()},
      "cost": {k: {u: [rnd(x["tpot"], 2), rnd(x["tok_s"])] for u, x in v.items()} for k, v in cost.items()},
      "stops": {k: [v["tokens"], v["finish"]] for k, v in O["stops"].items()}, "polar_len": len(pol["ids"])}
if MASK:
    L2["mask"] = {"allowed": O["mask"]["allowed"], "pieces": O["mask"]["pieces"], "fill": [rnd(x, 1) for x in O["mask"]["fill_us"]],
                  "model": [[[t[0], rnd(t[1], 4), t[2]] for t in s["model_top6"][:3]] for s in MASK["steps"]],
                  "free_first": [[s, rnd(p, 4)] for s, p in O["extract"]["free_first"]]}
if DET:
    L2["det"] = {k: {"first": O["det"][k]["first"], "gap": O["det"][k]["gap"]} for k in ("together16", "batch64_1", "batch64_2")}
    L2["det_len"] = [len(x["ids"]) for x in DET["runs"]["alone_1"]["answers"]]
if DETBI and "runs" in DETBI:
    L2["detbi_len"] = [len(x["ids"]) for x in DETBI["runs"]["alone_1"]["answers"]]
if EXACT:
    def pos(name):
        p = EXACT["positions"][name]
        return {"top": [[s, rnd(z, 3)] for _, s, z in p["top"][:20]], "ctx": p["context"],
                "temps": {T: {"p": [rnd(x, 5) for x in v["top_probs"][:12]], "beyond": rnd(v["beyond_top20"], 5),
                              "kept": v["kept"]} for T, v in p["temps"].items()},
                "hist": p["rest_hist"], "min_real": rnd(p["logit_min_real"], 2), "pad_max": rnd(p["padded_max"], 2)}
    L2["pos"] = {k: pos(k) for k in EXACT["positions"]}
    L2["repeat"] = {k: [rnd(v["target_p"], 4), [[s, rnd(p, 4)] for s, p in v["top"][:3]]] for k, v in EXACT["repeat"]["penalties"].items()}
    L2["top1_along"] = EXACT["top1_along"]
if DETOK:
    L2["detok"] = DETOK["texts"]
with open(os.path.join(SRC, "parts", "22_js_l2_data.js"), "w") as f:
    f.write("// written by src/code/l2_numbers.py from this lesson's runs and exact counts; do not edit by hand\n")
    # the em-dash (a token in some top-20 lists) is written as a JSON escape: no em-dash character anywhere in the page
    f.write("window.L2=" + json.dumps(L2, separators=(",", ":"), ensure_ascii=False).replace("\u2014", "\\u2014") + ";\n")
print(json.dumps({"cost_delta": O["cost_delta"], "grammar_delta": O["grammar_delta"]}, default=float))
