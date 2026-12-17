"""prose.py: every number the Reading and Advanced prose quotes, computed from out/ and the world (writes out/prose.json).

The parts carry @@KEY@@ where a measured number or a sentence built around measured numbers goes; build.sh fills them
from out/prose.json and stops if a key is missing. A sentence's wording is fixed here; its numbers come from the data,
so a rerun that changes a number changes the page, and a key with no data yet fails the build instead of guessing.
Called by make_data.py, which passes the data it has already gathered (D, the same object as window.RFD).
"""
import json, os

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
WORLD = os.path.normpath(os.path.join(HERE, "../../src/world"))


def f(v, d=3):
    s = f"{v:,.{d}f}"
    return s.replace("-", "−")


def pc(v, d=1):
    return f(100 * v, d) + "%"


def build(D):
    P = {}
    E, R, X = D["evals"], D["runs"], D.get("extras", {})
    wl = json.load(open(os.path.join(WORLD, "runs", "robin-grpo.json")))["rows"]
    se = X.get("se", {})
    ds = X.get("diff_se", {})

    def a3(k):
        return E[k]["all_three"]

    def a3se(k):
        return f"{f(a3(k))} (± {f(se[k])})" if k in se else f(a3(k))

    def diff(a, b):
        z = ds.get(f"{a} - {b}")
        return f"{'+' if z['diff'] >= 0 else '−'}{f(abs(z['diff']))} ± {f(z['se'])}" if z else "?"

    # ---- section 1: the first step
    s1 = D.get("step_one")
    if s1:
        G = s1["groups"]
        tot = sum(sum(g["r"]) for g in G)
        P["S1_PASS"] = str(tot)
        P["S1_RATE"] = pc(tot / 256)
        P["S1_SAME"] = str(sum(1 for g in G if sum(g["r"]) in (0, 16)))
        P["S1_AVG"] = f(tot / 16, 2)
        P["S1_SAMPLE"] = f(wl[0]["sample_s"], 2)
    w = X.get("worked")
    if w:
        P["S1_WORDS"] = "<code>" + ", ".join(w["words"]) + "</code>"
        P["S1_WP"] = str(sum(w["r"]))
        P["S1_MEAN"] = f(w["mean"], 4)
        P["S1_STD"] = f(w["std_sample"], 4)
        P["S1_APASS"] = f(w["adv_pass"], 2)
        P["S1_AFAIL"] = f(w["adv_fail"], 2)
    rr = X.get("rare")
    if rr:
        P["RARE_BIG"] = f(rr["1"]["pass"], 2)
        P["RARE_SMALL"] = f(-rr["1"]["fail"], 2)
        P["RARE_TOT"] = f(rr["1"]["total_abs"], 2)
        P["RARE_HALF"] = f(rr["8"]["total_abs"], 2)
        P["RARE_POP"] = f(rr["1_population_std"], 3)
        assert abs(rr["1"]["total_abs"] - rr["15"]["total_abs"]) < 1e-3 and abs(rr["15"]["fail"] + rr["1"]["pass"]) < 1e-3
    P["RUN_MIN"] = f(sum(r["step_s"] for r in wl) / 60, 1)

    # ---- section 2: the check
    ca = X.get("check")
    if ca:
        P["GOLD_HO"] = str(ca["heldout"]["pass_all_three"])
        P["GOLD_HO_RATE"] = f(ca["heldout"]["rate"])
        P["GOLD_TR_RATE"] = f(ca["train_pool"]["rate"])
        P["GOLD_MEN"] = f(ca["heldout"]["mentions"], 1)
        P["IMPOSSIBLE_TR"] = str(ca["train_pool"]["impossible_requests"])

    # ---- section 3: the run's curves (the first 200 steps of run long are robin-grpo)
    L = R.get("long")
    if L:
        first = lambda key: [p for p in L[key] if p[0] <= 10][0][1]
        at200 = lambda key: [p for p in L[key] if p[0] == 200][0][1]
        P["R_FIRST"] = f(first("reward10"))
        P["R_LAST"] = f(at200("reward10"))
        P["KL_FIRST"] = f(first("kl10"), 4)
        P["KL_LAST"] = f(at200("kl10"), 4)
        P["LEN_FIRST"] = f(first("len10"), 0)
        P["LEN_LAST"] = f(at200("len10"), 0)
        P["END_FIRST"] = pc(first("ended10"))
        P["END_LAST"] = pc(at200("ended10"))
        P["SAME_FIRST"] = f(first("same10"), 1)
        P["SAME_LAST"] = f(at200("same10"), 1)
        P["SAME_FIRST_PC"] = pc(first("same10") / 16, 0)
        P["SAME_LAST_PC"] = pc(at200("same10") / 16, 0)
        P["TEACH_FIRST"] = f(16 - first("same10"), 1)
        P["TEACH_LAST"] = f(16 - at200("same10"), 1)
        kt = E["long-s200"]["kl_t1"]
        P["KL_ANS_EVAL"] = f(kt["per_answer"], 2)
        P["KL_ANS_LEN"] = f(kt["answer_tokens"], 0)
        P["KL_ANS_TOK"] = f(kt["per_token"], 4)
        cu = [p for p in D["curves"].get("long", []) if p[0] <= 200]
        if cu:
            P["H_CURVE"] = ", ".join(f"{f(v)} at step {s}" for s, v in cu)
            P["H_200"] = f(cu[-1][1])
    ps = X.get("p_same")
    if ps and ps.get("at"):
        P["P_START"] = f(ps["p_start"], 3)
        P["P_END"] = f(ps["p_end"], 3)
        P["PS16_START"] = f(ps["at"]["g16"]["start"], 3)
        P["PS16_END"] = f(ps["at"]["g16"]["end"], 3)
        P["PS4_END"] = f(ps["at"]["g4"]["end"], 3)
    P["SAMPLE_SHARE"] = pc(sum(r["sample_s"] for r in wl) / sum(r["step_s"] for r in wl), 0)
    P["SAMPLE_S"] = f(sum(r["sample_s"] for r in wl) / len(wl), 2)
    P["STEP_S"] = f(sum(r["step_s"] for r in wl) / len(wl), 2)
    g = D.get("guest")
    if g:
        P["G_STEPS"] = str(g["steps_run"])
        P["G_MIN"] = f(g["wall_s"] / 60, 0)
        P["G_SAMPLE_SHARE"] = pc(g["sample_s"] / g["step_s"], 0)
        P["G_SAMPLE_S"] = f(g["sample_s"], 1)
        P["G_STEP_S"] = f(g["step_s"], 1)
    if "rft" in D and D["rft"]:
        P["RFT_KEPT"] = f"{D['rft']['answers_kept']:,}"
    if "dpo2" in D and D["dpo2"]:
        P["DPO2_ANSWERS"] = f"{D['dpo2']['answers_sampled']:,}"
    P["N_RUNS"] = str(sum(1 for k in E if not k.startswith("robin-") and k not in ("long", "long-s200")))

    # sentences: wording in prose_text.py, which reads P and the data
    import prose_text
    P.update(prose_text.sentences(D, P, f, pc, a3, a3se, diff))
    return P


if __name__ == "__main__":
    print("run make_data.py, which calls prose.build")
