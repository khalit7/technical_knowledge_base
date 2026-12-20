"""Checks of lesson 2's page (run from anywhere: python3 src/code/check_page.py).
Numbers the prose and tables state are those of out/l2.json, out/l2_exact.json and the world's numbers.json:
each check is a text that must appear in the built page, formatted from the data (half-up rounding, as l2_numbers.py does)."""
import math, json, os, sys
from decimal import Decimal, ROUND_HALF_UP
HERE = os.path.dirname(os.path.abspath(__file__)); SRC = os.path.dirname(HERE)
WORLD = os.path.normpath(os.path.join(SRC, "../../src/world"))
import re
page = open(os.path.join(SRC, "../index.html"), encoding="utf-8").read()
page = re.sub(r"<script.*?</script>", " ", page, flags=re.S)   # prose and tables only: a number in the JS data must not count
O = json.load(open(os.path.join(SRC, "out/l2.json")))
E = json.load(open(os.path.join(SRC, "out/l2_exact.json")))
DESK = json.load(open(os.path.join(SRC, "runs/l2_desk.json")))
N = json.load(open(os.path.join(WORLD, "numbers.json")))
nv = lambda k: N[k]["value"] if isinstance(N[k], dict) else N[k]
def r(v, d):
    q = Decimal(1).scaleb(-d); x = Decimal(str(v)).quantize(q, rounding=ROUND_HALF_UP)
    return f"{x:,.{d}f}"
pc = lambda v, d=1: r(v * 100, d) + "%"
U = E["positions"]["uncertain"]; C = E["positions"]["confident"]; R = E["repeat"]["penalties"]; D = O["det"]; M = O["mask"]
F = D["flip"]; CMP = DESK["compile"]
checks = [
    # section 9's worked flip (from l2_det.json, the desk's polar top 20 and the full-logit run)
    f"At answer token {F['token']}", f"log-probability &minus;{r(-F['alone_lp'][0], 4)}, {pc(math.exp(F['alone_lp'][0]))} each",
    f"was {r(F['alone_top3'][1][1] - F['alone_top3'][2][1], 3)} lower", f"(id {F['alone_ids'][0]} against {F['alone_ids'][1]})",
    f"&minus;{r(-F['b64_lp'][0], 4)} ({pc(math.exp(F['b64_lp'][0]))}) against", f"&minus;{r(-F['b64_lp'][1], 4)} ({pc(math.exp(F['b64_lp'][1]))})",
    f"came out {r(F['b64_lp'][0] - F['b64_lp'][1], 3)} higher",
    *[f"{v:,} at T {T}" for T, v in E["minp_high_T"].items() if T in ("2", "5")], f"({r(E['flip_logits']['can'], 3)} each" if E['flip_logits']['can'] == E['flip_logits']['often'] else "FLIP LOGITS DIFFER",
    # section 5: sampling plus the penalty against greedy at 64 users, as a share of the penalised step
    f"the step takes {r(O['cost']['qwen_full']['c64']['tpot'] - O['cost']['greedy']['c64']['tpot'], 2)} ms more than greedy's, {pc((O['cost']['qwen_full']['c64']['tpot'] - O['cost']['greedy']['c64']['tpot']) / O['cost']['qwen_full']['c64']['tpot'], 2)} of its {r(O['cost']['qwen_full']['c64']['tpot'], 2)} ms",
    # section 6: the compile timing
    f"({r(min(x['first_ttft_ms'] for x in CMP), 1)} to {r(max(x['first_ttft_ms'] for x in CMP), 1)} ms)",
    f"({r(min(x['again_ttft_ms'] for x in CMP), 1)} to {r(max(x['again_ttft_ms'] for x in CMP), 1)} ms)",
    # world, one value per page (the desk, vllm.one)
    r(nv("vllm.one.tpot_ms.median"), 2) + " ms", r(nv("model.7B.floor_ms"), 2) + " ms",
    # section 1
    r(U["top"][0][2], 2).rstrip("0").rstrip("."), pc(U["temps"]["1.0"]["top_probs"][0]), pc(U["temps"]["1.0"]["top_probs"][1]),
    pc(U["temps"]["1.0"]["beyond_top20"]), f"{E['top1_over_0.99']} positions", f"under 50% at {E['top1_under_0.5']}",
    f"{O['hf']['agreement']['argmax_equals_desk_token']} of the 359", "151,665", "152,064", "399",
    # section 3: temperature table
    *[pc(U["temps"][T]["top_probs"][0]) for T in ("0.5", "0.7", "1.0", "1.5", "2.0")],
    *[pc(U["temps"][T]["beyond_top20"], 2 if U["temps"][T]["beyond_top20"] < 0.01 else 1) for T in ("0.5", "0.7", "1.0", "1.5", "2.0")],
    # section 4: kept counts
    *[r(U["temps"][T]["kept"][k], 0) for T in ("1.5", "2.0") for k in ("top_p_0.8", "top_p_0.95", "min_p_0.1")],
    pc(C["temps"]["1.0"]["top_probs"][0]),
    # section 5: penalties and cost
    pc(R["none"]["target_p"]), pc(R["rep_1.05"]["target_p"]), pc(R["rep_1.3"]["target_p"]), pc(R["freq_0.5"]["target_p"]),
    *[r(O["cost"][s][c]["tpot"], 2) for s in ("greedy", "qwen_no_penalty", "qwen_full", "min_p") for c in ("c1", "c64")],
    *[r(O["cost"][s]["c64"]["tok_s"], 0) for s in ("greedy", "qwen_no_penalty", "qwen_full", "min_p")],
    # section 6: the mask
    pc(O["extract"]["free_first"][0][1], 2), f"{M['allowed'][0]} tokens at the first step", r(M["allowed"][6], 0),
    r(M["fill_us_min"], 2) + " to " + r(M["fill_us_max"], 1) + " µs", r(M["fill_us_sum"], 0) + " µs", r(M["compile_ms"], 1) + " ms",
    r(O["grammar_cost"]["schema"]["c1"]["tpot"], 3) + " ms per output token with the schema against " + r(O["grammar_cost"]["free"]["c1"]["tpot"], 3) + " without",
    r(O["grammar_cost"]["schema"]["c64"]["tpot"], 2) + " with against " + r(O["grammar_cost"]["free"]["c64"]["tpot"], 2) + " without at 64 users",
    # section 7: stops
    *[str(O["stops"][k]["tokens"]) for k in ("max30", "stop_arctic", "stop_fur_id")],
    # section 9: batches
    *[f"{D[k]['answers_differing']} of 16" for k in ("together16", "batch64_1", "batch64_2")],
    f"{D['together16']['answers_differing']} of those", f"there are {len(D['gaps_all'])}", f"equal in {D['gap_zero']} cases",
    f"differ on {D['b64_1_vs_2']} of the 16" if f"differ on {D['b64_1_vs_2']} of the 16" in page else f"on {D['b64_1_vs_2']} of the 16",
    f"{O['hf']['matmul']['2']['elements_differing']} of the 18,944 results came out different",
    r(O["detbi"]["cost"]["c1"], 1) + " ms", r(O["detbi"]["cost"]["c64"], 1) + " ms",
    # the claims the puzzle rests on
    *[f"token {n})" for n in O["seeds"]["noseed_first_diff"]],
    f"at token {O['seeds']['seeded_first_diff'][0]}" if len(set(O["seeds"]["seeded_first_diff"])) == 1 else "SEEDED RUNS DIFFER",
    f"{D['batch64_1']['answers_differing']} of those tokens", f"position by position, {r(D['batch64_1']['positions_differing'], 0)} of the {r(D['together16']['tokens_ref'], 0)} tokens differ among 64",
    pc(D["batch64_1"]["answers_differing"] / D["together16"]["tokens_ref"]) + " of the tokens",
    f"of {r(D['together16']['tokens_ref'], 0)} tokens chosen differently",
    *[f"{min(x for x in D[k]['first'] if x)} to {max(x for x in D[k]['first'] if x)}" for k in ("together16", "batch64_1", "batch64_2")],
    f"64 &divide; {r(O['cost']['greedy']['c64']['tpot'], 2)} ms &asymp; {r(64000 / O['cost']['greedy']['c64']['tpot'], 0)} (from the unrounded median, {r(O['cost']['greedy']['c64']['tpot'], 3)} ms",   # course rule: never compute from a rounded number
    r(O["cost"]["qwen_no_penalty"]["c64"]["tpot"], 3) + " and " + r(O["cost"]["qwen_full"]["c64"]["tpot"], 3) + " ms",
    "answers of " + ", ".join(str(round(x["out_len_mean"])) for x in DESK["grammar_cost"]["free"]["c1"]["reps"][:2]) + " and " + str(round(DESK["grammar_cost"]["free"]["c1"]["reps"][2]["out_len_mean"])),
    "one outlier at " + r(max(x["tpot_ms_median"] for x in DESK["grammar_cost"]["free"]["c64"]["reps"]), 2) + " ms",
]
bad = 0
for s in checks:
    if s.replace("µ", "&micro;") not in page and s not in page:
        print("NOT ON PAGE:", s); bad += 1
print("check_page:", "ok" if not bad else f"{bad} problems", f"({len(checks)} checks)"); sys.exit(1 if bad else 0)
