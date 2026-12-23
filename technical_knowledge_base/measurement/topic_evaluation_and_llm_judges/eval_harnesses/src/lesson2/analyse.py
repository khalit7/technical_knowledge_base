"""analyse.py: every number lesson 2's Reading tab quotes, from the runs in out/ (seconds, standard library only).

Inputs: out/formats.json (formats.py: robin, four request formats, CPU), out/rules.json (rules.py: the world's own
answers read by three versions of the word rule), out/guest.json (guest.py: Qwen2.5-0.5B base and Instruct on 200
MMLU items), ../spread/data/repro_raw.json (the old page's Instruct generations, reused for its chat outputs).
Writes out/lesson2.json.
Conventions (as lesson 1): a point is a percentage point; standard deviations use n - 1 (statistics.stdev); a paired
comparison takes per-item differences d, its standard error is stdev(d) / sqrt(n) and its 95% interval
mean(d) +- 1.96 SE. For robin an item is a request and its value the share of its 4 answers that pass.
"""
import json, math, os, re, statistics as st

HERE = os.path.dirname(os.path.abspath(__file__))
O = os.path.join(HERE, "out")
r4 = lambda x: round(x, 4)


from decimal import Decimal, ROUND_HALF_UP


def pts(x):
    """a share as points with one decimal, rounded half up (the page's printed form)"""
    return str(Decimal(repr(x * 100)).quantize(Decimal("0.1"), rounding=ROUND_HALF_UP))


def pair(a, b):
    """b minus a, paired by item."""
    d = [y - x for x, y in zip(a, b)]
    m, s = st.mean(d), st.stdev(d) / math.sqrt(len(d))
    return {"a": r4(st.mean(a)), "b": r4(st.mean(b)), "diff": r4(m), "se": r4(s), "lo": r4(m - 1.96 * s), "hi": r4(m + 1.96 * s),
            "fixed": sum(1 for x, y in zip(a, b) if y > x), "broken": sum(1 for x, y in zip(a, b) if y < x), "n": len(d),
            "p": {"diff": pts(m), "se": pts(s), "lo": pts(m - 1.96 * s), "hi": pts(m + 1.96 * s)}}


res = {}
# ---------------------------------------------------------------- robin: formats (CPU)
F = json.load(open(os.path.join(O, "formats.json")))
rob = {}
for key, v in F["runs"].items():
    name, fmt = key.split("/")
    rob.setdefault(name, {})[fmt] = [x / 4 for x in v["per_request_all_three"]]
res["robin_formats"] = {}
for name, fm in rob.items():
    r = {f: {"score": r4(st.mean(v))} for f, v in fm.items()}
    for f in fm:
        if f != "chat":
            r[f]["vs_chat"] = pair(fm["chat"], fm[f])
    res["robin_formats"][name] = r
    res["robin_formats"][name]["example_prompts"] = {k.split("/")[1]: v["example_prompt"] for k, v in F["runs"].items() if k.startswith(name + "/")}
# round 2: the rise from SFT to GRPO with and without the chat tokens, and the gap between the two rises
res["robin_formats"]["sft_to_grpo"] = {f: pair(rob["robin-sft"][f], rob["robin-grpo"][f]) for f in ("chat", "nochat")}
res["robin_formats"]["sft_to_grpo"]["chat_minus_nochat"] = pair(
    [g - s for s, g in zip(rob["robin-sft"]["nochat"], rob["robin-grpo"]["nochat"])],
    [g - s for s, g in zip(rob["robin-sft"]["chat"], rob["robin-grpo"]["chat"])])

# ---------------------------------------------------------------- robin: rules (the world's GPU answers)
R = json.load(open(os.path.join(O, "rules.json")))
res["robin_rules"] = {}
for name, rr in R["checkpoints"].items():
    v = {k: [x / 4 for x in rr[k]["per_request_all_three"]] for k in rr}
    res["robin_rules"][name] = {k: r4(st.mean(v[k])) for k in v}
    res["robin_rules"][name]["world_vs_exact"] = pair(v["exact"], v["world"])
    res["robin_rules"][name]["substring_vs_world"] = pair(v["world"], v["substring"])
rv = {n: {k: [x / 4 for x in R["checkpoints"][n][k]["per_request_all_three"]] for k in R["rules"]} for n in R["checkpoints"]}
# round 4: the anywhere rule against the course's rule on robin-dpo, counted in answers (requests where it gains or loses)
_w, _s = R["checkpoints"]["robin-dpo"]["world"]["per_request_all_three"], R["checkpoints"]["robin-dpo"]["substring"]["per_request_all_three"]
res["robin_rules"]["substring_vs_world_answers"] = {
    "answers_gained": sum(b - a for a, b in zip(_w, _s) if b > a), "requests_gaining": [i for i, (a, b) in enumerate(zip(_w, _s)) if b > a],
    "answers_lost": sum(a - b for a, b in zip(_w, _s) if a > b), "requests_losing": [i for i, (a, b) in enumerate(zip(_w, _s)) if a > b]}
res["robin_rules"]["grpo_gain"] = {k: pair(rv["robin-dpo"][k], rv["robin-grpo"][k]) for k in R["rules"]}
# does the reading rule change the size of GRPO's gain? per request: (gain under exact) - (gain under world)
res["robin_rules"]["gain_exact_minus_world"] = pair([g - d for d, g in zip(rv["robin-dpo"]["world"], rv["robin-grpo"]["world"])],
                                                    [g - d for d, g in zip(rv["robin-dpo"]["exact"], rv["robin-grpo"]["exact"])])
res["robin_rules"]["sft_gain"] = {k: pair(rv["robin-sft"][k], rv["robin-dpo"][k]) for k in R["rules"]}
# the machine as a choice: the same requests and seeds, answers drawn on the GPU (the world's) and on the CPU (formats.py)
res["machine"] = {}
for name in rob:
    gpu = [x / 4 for x in R["checkpoints"][name]["world"]["per_request_all_three"]]
    res["machine"][name] = pair(gpu, rob[name]["chat"])

# ---------------------------------------------------------------- the guest (Qwen2.5-0.5B base and Instruct, 200 MMLU items)
GP = os.path.join(O, "guest.json")
if os.path.exists(GP):
    G = json.load(open(GP))
    OLD = json.load(open(os.path.join(HERE, "../spread/data/repro_raw.json")))["rows"][:200]
    LET = "ABCD"
    am = lambda v: max(range(len(v)), key=lambda i: v[i])

    def strict(t):
        t = t.strip()
        return t[0] if t and t[0] in LET and (len(t) == 1 or not t[1].isalnum()) else None

    def lenient(t):
        m = re.search(r"answer is[:\s]*\(?([ABCD])\b", t, re.I) or re.search(r"\b([ABCD])\b", t)
        return m.group(1) if m else None

    gs = {}
    NI = len(G["Qwen/Qwen2.5-0.5B-Instruct"]["rows"]) if "Qwen/Qwen2.5-0.5B-Instruct" in G else 0
    ALLF = ["letter0", "fmt:paren", "fmt:lower", "fmt:dash", "fmt:inline", "fmt:nohead", "fmt:perm"]
    C = {}
    for key, mid in (("base", "Qwen/Qwen2.5-0.5B"), ("instruct", "Qwen/Qwen2.5-0.5B-Instruct")):
        if mid not in G:
            continue
        rows = G[mid]["rows"]
        c = {}
        if key == "base":
            c["letter5"] = [int(am(r["letter5"]) == r["g"]) for r in rows]
            c["letter0"] = [int(am(r["letter0"]) == r["g"]) for r in rows]
        else:   # Instruct's letters: from greedy.py (December) when it has them, else the October run (c1, c2); a forward pass has no decoding settings
            GQ = json.load(open(os.path.join(O, "greedy.json"))) if os.path.exists(os.path.join(O, "greedy.json")) else {}
            c["letter5"] = [int(am(v) == g) for v, g in zip(GQ["letter5"], GQ["g"])] if "letter5" in GQ else [int(am(o["c1"]) == o["g"]) for o in OLD]
            c["letter0"] = [int(am(v) == g) for v, g in zip(GQ["letter0"], GQ["g"])] if "letter0" in GQ else [int(am(o["c2"]) == o["g"]) for o in OLD]
        c["cloze"] = [int(am([x[0] for x in r["cloze0"]]) == r["g"]) for r in rows]
        c["cloze_norm"] = [int(am([x[0] / (x[2] - 1) for x in r["cloze0"]]) == r["g"]) for r in rows]
        for f in ALLF[1:]:
            if "fmt:" + f[4:] in rows[0] or f == "fmt:perm":
                c[f] = [int(am(r[f]) == (3 - r["g"] if f == "fmt:perm" else r["g"])) for r in rows]
        c["noq"] = [int(am(r["noq"]) == r["g"]) for r in rows]
        if key == "instruct":
            c["gen_raw_strict"] = [int(strict(o["c6g"]) == LET[o["g"]]) for o in OLD]
            c["gen_chat_strict"] = [int(strict(o["c7g"]) == LET[o["g"]]) for o in OLD]
            c["gen_chat_lenient"] = [int(lenient(o["c7g"]) == LET[o["g"]]) for o in OLD]
            c["gen_chat_instr"] = [int(strict(o["c9g"]) == LET[o["g"]]) for o in OLD]
        C[key] = c
        acc = {k: r4(st.mean(v)) for k, v in c.items()}
        info = {"acc": acc, "n": {k: len(v) for k, v in c.items()}, "complete": G[mid].get("complete", True), "wall_s": G[mid]["wall_s"]}
        if key == "base":
            info["mass0"] = r4(st.mean(r["mass0"] for r in rows))
            info["mass0_min"] = r4(min(r["mass0"] for r in rows))
            info["mass5"] = r4(st.mean(r["mass5"] for r in rows))
            gc = [r["gen_chat"] for r in rows if "gen_chat" in r]
            info["gen_chat50"] = {"n": len(gc), "strict_found": sum(strict(t) is not None for t in gc),
                                  "strict_right": sum(strict(t) == LET[r["g"]] for t, r in zip(gc, rows)),
                                  "lenient_right": sum(lenient(t) == LET[r["g"]] for t, r in zip(gc, rows)),
                                  "examples": gc[:6]}
        info["vs"] = {"shots_5_vs_0": pair(c["letter0"], c["letter5"]),
                      "cloze_vs_letter0": pair(c["letter0"][:len(c["cloze"])], c["cloze"]),
                      "norm_vs_cloze": pair(c["cloze"], c["cloze_norm"]),
                      "noq_vs_letter0": pair(c["letter0"][:len(c["noq"])], c["noq"])}
        fm = [f for f in ALLF if f in c]
        info["formats"] = {f: {"acc": acc[f], "n": len(c[f]), "vs_orig": pair(c["letter0"][:len(c[f])], c[f]) if f != "letter0" else None} for f in fm}
        if key == "instruct":
            info["vs"]["chat_vs_raw"] = pair(c["gen_raw_strict"], c["gen_chat_strict"])
            info["vs"]["lenient_vs_strict"] = pair(c["gen_chat_strict"], c["gen_chat_lenient"])
            info["vs"]["instr_vs_chat"] = pair(c["gen_chat_strict"], c["gen_chat_instr"])
            info["vs"]["letter_vs_gen_raw"] = pair(c["gen_raw_strict"], c["letter0"])
        gs[key] = info
    if "instruct" in C:
        # base against Instruct, paired by item, on the items both passes read
        gs["instruct_minus_base"] = {}
        for k in C["instruct"]:
            if k in C["base"]:
                m = min(len(C["base"][k]), len(C["instruct"][k]))
                gs["instruct_minus_base"][k] = dict(pair(C["base"][k][:m], C["instruct"][k][:m]), n=m)
        # the same formats on the same first NI items, for both models: spread and order
        fm = [f for f in ALLF if f in C["instruct"] and f in C["base"]]
        m = min(len(C["instruct"][f]) for f in fm)
        sub = {k: {f: r4(st.mean(C[k][f][:m])) for f in fm} for k in ("base", "instruct")}
        same = sum(1 for i in range(len(fm)) for j in range(i + 1, len(fm))
                   if (sub["base"][fm[i]] - sub["base"][fm[j]]) * (sub["instruct"][fm[i]] - sub["instruct"][fm[j]]) > 0)
        gs["formats_common"] = {"n": m, "formats": fm, "acc": sub, "pairs_same_order": same, "pairs": len(fm) * (len(fm) - 1) // 2,
                                "spread_pts": {k: pts(max(sub[k].values()) - min(sub[k].values())) for k in sub}}
    gs["base_formats_200"] = {"spread_pts": pts(max(st.mean(C["base"][f]) for f in ALLF) - min(st.mean(C["base"][f]) for f in ALLF))}
    res["guest"] = gs

# ---------------------------------------------------------------- round 1: the Instruct guest with true greedy decoding (greedy.py)
GR = os.path.join(O, "greedy.json")
if os.path.exists(GR) and "guest" in res:
    Q = json.load(open(GR))
    OLD = json.load(open(os.path.join(HERE, "../spread/data/repro_raw.json")))["rows"][:200]
    gold = Q["g"]
    LET = "ABCD"
    am = lambda v: max(range(len(v)), key=lambda i: v[i])

    def strict(t):
        t = t.strip()
        return t[0] if t and t[0] in LET and (len(t) == 1 or not t[1].isalnum()) else None

    def lenient(t):
        m = re.search(r"answer is[:\s]*\(?([ABCD])\b", t, re.I) or re.search(r"\b([ABCD])\b", t)
        return m.group(1) if m else None
    gq = {"decoding": Q["decoding"], "torch": Q["torch"], "transformers": Q["transformers"], "wall_s": Q["wall_s"], "acc": {}, "found": {}}
    C = {}
    for k in ("plain6", "instr6", "chat6", "nosys6", "chat96"):
        if k in Q:
            C[k] = [int(strict(t) == LET[g]) for t, g in zip(Q[k], gold)]
            gq["found"][k] = sum(strict(t) is not None for t in Q[k])
    if "chat96" in Q:
        C["chat96_lenient"] = [int(lenient(t) == LET[g]) for t, g in zip(Q["chat96"], gold)]
    for k in ("letter0", "letter5"):
        if k in Q:
            C[k] = [int(am(v) == g) for v, g in zip(Q[k], gold)]
    gq["acc"] = {k: r4(st.mean(v)) for k, v in C.items()}
    # the same readings in the October run (repetition penalty 1.1)
    old = {"plain6": [int(strict(o["c6g"]) == LET[o["g"]]) for o in OLD], "chat96": [int(strict(o["c7g"]) == LET[o["g"]]) for o in OLD],
           "chat96_lenient": [int(lenient(o["c7g"]) == LET[o["g"]]) for o in OLD], "instr6": [int(strict(o["c9g"]) == LET[o["g"]]) for o in OLD]}
    gq["old_penalty_1_1"] = {k: r4(st.mean(v)) for k, v in old.items()}
    gq["old_found"] = {"plain6": sum(strict(o["c6g"]) is not None for o in OLD), "chat96": sum(strict(o["c7g"]) is not None for o in OLD)}
    gq["old_pick_disagree_letter_vs_plain6"] = sum(LET[am(o["c2"])] != strict(o["c6g"]) for o in OLD)
    if "letter0" in Q:
        gq["letter0_max_abs_diff_vs_october"] = round(max(abs(a - b) for v, o in zip(Q["letter0"], OLD) for a, b in zip(v, o["c2"])), 4)
        gq["pick_disagree_letter_vs_plain6"] = sum(LET[am(v)] != strict(t) for v, t in zip(Q["letter0"], Q["plain6"]))
        gq["right_wrong_disagree_letter_vs_plain6"] = sum(a != b for a, b in zip(C["letter0"], C["plain6"]))
    gq["vs"] = {}
    for name, a_, b_ in (("chat_vs_plain", "plain6", "chat6"), ("chat96_vs_chat6", "chat6", "chat96"), ("lenient_vs_strict", "chat96", "chat96_lenient"),
                         ("instr_vs_chat", "chat6", "instr6"), ("nosys_vs_chat", "chat6", "nosys6"), ("nosys_vs_plain", "plain6", "nosys6"),
                         ("letter_vs_plain6", "plain6", "letter0"), ("shots_5_vs_0", "letter0", "letter5")):
        if a_ in C and b_ in C:
            gq["vs"][name] = pair(C[a_], C[b_])
    for name in ("plain6", "chat96", "chat96_lenient", "instr6"):
        if name in C:
            gq["vs"]["penalty_effect_" + name] = pair(old[name], C[name])   # true greedy minus the October reading
    # base against Instruct, both from December runs
    B = json.load(open(os.path.join(O, "guest.json")))["Qwen/Qwen2.5-0.5B"]["rows"]
    for k in ("letter0", "letter5"):
        if k in C:
            gq["vs"]["instruct_minus_base_" + k] = pair([int(am(r[k]) == r["g"]) for r in B], C[k])
    gq["examples"] = {i: {k: Q[k][i][:120] for k in ("plain6", "chat6", "chat96", "instr6", "nosys6") if k in Q} for i in (0, 3, 9, 10, 11, 12)}
    res["greedy"] = gq

# ---------------------------------------------------------------- round 2: why the GSM8K counts of section 3 are low
# per run (the Advanced tab's lm-eval and Inspect runs of the guest): replies right under the best of the seven rules,
# and replies in which the right number appears anywhere (not inside a longer number)
X = os.path.join(HERE, "../data/extract.json")
if os.path.exists(X):
    rows = json.load(open(X))["rows"]
    res["gsm8k_low"] = {run: {"n": len([r for r in rows if r["run"] == run]),
                              "right_best_rule": int(sum(max(v[1] for v in r["extract"].values()) for r in rows if r["run"] == run)),
                              "target_appears": sum(bool(re.search(r"(?<![\d.])" + re.escape(r["target"]) + r"(?!\d)", r["text"]))
                                                    for r in rows if r["run"] == run)}
                        for run in ("lmeval", "inspect")}

json.dump(res, open(os.path.join(O, "lesson2.json"), "w"), indent=1)
print(json.dumps(res, indent=1)[:6000])
