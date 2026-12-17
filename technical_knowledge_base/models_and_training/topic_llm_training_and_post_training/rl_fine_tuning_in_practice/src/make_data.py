"""make_data.py: writes parts/22_js_rf_0data.js (window.RFD) from this page's out/ and the course world.
Run by build.sh before assembling the page. Every number a figure draws comes from here.
"""
import json, os

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
WORLD = os.path.normpath(os.path.join(HERE, "../../src/world"))
ROOT_L0 = os.path.normpath(os.path.join(HERE, "../../src/l0"))


def j(path):
    return json.load(open(path)) if os.path.exists(path) else None


def o(name):
    return j(os.path.join(OUT, name))


def smooth(rows, key, k=10):
    """Mean of each block of k steps: [[last step of the block, mean]]."""
    out = []
    for b in range(0, len(rows) - k + 1, k):
        blk = rows[b:b + k]
        out.append([blk[-1]["step"], round(sum(r[key] for r in blk) / k, 5)])
    return out


EVALS = {}


def run_series(name, quick, final_eval, start_eval, steps=(25, 50, 100, 150, 200), final_step=200):
    """Held-out all three at step 0 (the start), the saved steps (quick evals) and the end (full eval)."""
    pts = [[0, start_eval["all_three"]]] if start_eval else []
    for s in steps:
        k = f"{name}-s{s:03d}"
        if quick and k in quick:
            pts.append([s, quick[k]["all_three"]])
        elif k in EVALS:
            pts.append([s, EVALS[k]["all_three"]])
    if final_eval and (not pts or pts[-1][0] < final_step):
        pts.append([final_step, final_eval["all_three"]])
    return pts


def main():
    nums = j(os.path.join(WORLD, "numbers.json"))
    quick = o("quick.json") or {}
    D = {"world": {}, "runs": {}, "evals": {}, "curves": {}}
    for ck in ("robin-base", "robin-sft", "robin-dpo", "robin-grpo"):
        e = j(os.path.join(WORLD, "runs", f"eval_{ck}.json"))
        if e:
            D["world"][ck] = {k: e[k] for k in ("heldout_loss", "word_use", "all_three", "answer_tokens", "ended")}
            D["world"][ck]["lesson0"] = e["lesson0"]["samples"][0]["text"]
    for f in sorted(os.listdir(OUT)) if os.path.isdir(OUT) else []:
        if f.startswith("eval_") and f.endswith(".json"):
            e = o(f)
            e.pop("per_prompt_all_three", None)
            D["evals"][f[5:-5]] = e
    for f in sorted(os.listdir(OUT)) if os.path.isdir(OUT) else []:
        if f.startswith("grpo_") and f.endswith(".json"):
            g = o(f); nm = f[5:-5]
            rows = g["rows"]
            D["runs"][nm] = {"config": g["config"], "init": g["init"], "reference": g["reference"], "wall_s": g["wall_s"],
                             "reward10": smooth(rows, "reward"), "all3_10": smooth(rows, "all_three") if "all_three" in rows[0] else None,
                             "kl10": smooth(rows, "kl"), "len10": smooth(rows, "answer_tokens"), "ended10": smooth(rows, "ended"),
                             "same10": smooth(rows, "groups_all_same"), "rep10": smooth(rows, "repeats"),
                             "gn10": smooth(rows, "grad_norm"),
                             "sample_s": round(sum(r["sample_s"] for r in rows) / len(rows), 3),
                             "step_s": round(sum(r["step_s"] for r in rows) / len(rows), 3),
                             "first10": {k: round(sum(r[k] for r in rows[:10]) / 10, 4) for k in ("reward", "kl", "answer_tokens", "ended", "groups_all_same", "repeats")},
                             "last10": {k: round(sum(r[k] for r in rows[-10:]) / 10, 4) for k in ("reward", "kl", "answer_tokens", "ended", "groups_all_same", "repeats")}}
            start = D["evals"].get("robin-sft" if g["init"] == "robin-sft" else "robin-dpo")
            steps = tuple(g.get("saved", [])) or (25, 50, 100, 150, 200)
            EVALS.update(D["evals"])
            D["curves"][nm] = run_series(nm, quick, D["evals"].get(nm), start, steps, g["config"].get("steps", 200))
    wl = j(os.path.join(WORLD, "runs", "robin-grpo.json"))["rows"]
    D["world_timing"] = {"sample_s": round(sum(r["sample_s"] for r in wl) / len(wl), 3), "step_s": round(sum(r["step_s"] for r in wl) / len(wl), 3)}
    D["step_one"] = None
    s1 = o("step_one.json")
    if s1:
        D["step_one"] = {"reward_mean": s1["reward_mean"],
                         "groups": [{"words": g["words"], "r": [a["all_three"] for a in g["answers"]],
                                     "used": [[int(u) for u in a["used"]] for a in g["answers"]],
                                     "tokens": [a["tokens"] for a in g["answers"]]} for g in s1["groups"]]}
    for nm in ("rft", "dpo2"):
        x = o(f"{nm}_{nm}.json")
        if x:
            D[nm] = {k: v for k, v in x.items() if k not in ("rows", "weights_sha256")}
    D["repro"] = o("repro_check.json")
    D["guest"] = None
    g = o("guest.json")
    if g and g.get("wall_s"):   # written as the guest runs; use it only once finished
        D["guest"] = {"config": g["config"], "evals": [{k: e[k] for k in ("step", "accuracy", "length", "cut_off")} for e in g["evals"]],
                      "reward10": smooth(g["rows"], "reward"), "len10": smooth(g["rows"], "length"), "kl10": smooth(g["rows"], "kl"),
                      "cut10": smooth(g["rows"], "cut_off"),
                      "sample_s": round(sum(r["sample_s"] for r in g["rows"]) / len(g["rows"]), 2),
                      "step_s": round(sum(r["step_s"] for r in g["rows"]) / len(g["rows"]), 2),
                      "steps_run": g.get("steps_run"), "wall_s": g.get("wall_s")}
    D["groups_l0"] = j(os.path.join(ROOT_L0, "groups.json"))
    extra = o("extras.json")
    if extra:
        D["extras"] = extra
    # Advanced A3: one row per evaluated model
    DESC = [("robin-sft", "robin-sft (lesson 8)"), ("robin-dpo", "robin-dpo (lesson 10)"), ("robin-grpo", "robin-grpo (the world's file)"),
            ("long-s200", "GRPO, regenerated, step 200"), ("seed1", "GRPO, seed 1"), ("long", "GRPO continued to step 400"),
            ("g4", "G = 4, 64 requests a step"), ("g8", "G = 8, 32 requests a step"), ("beta0.01", "β = 0.01"), ("beta0.16", "β = 0.16"),
            ("frac", "partial-credit reward"), ("from_sft", "GRPO from robin-sft"), ("rft", "RFT, 51,200 answers"), ("rft_lr1e-4", "RFT at 10x the rate"), ("dpo2", "two more DPO rounds")]
    se = (D.get("extras") or {}).get("se", {})
    rows = []
    for k, label in DESC:
        e = D["evals"].get(k)
        if not e:
            continue
        kl = e.get("kl_t1", {})
        rows.append([label, f"{e['all_three']:.3f}" + (f" ± {se[k]:.3f}" if k in se else ""), f"{e['story_words_loss']:.3f}",
                     f"{e['answer_tokens']:.1f}", f"{100 * e['ended']:.1f}%", f"{e['repeats']:.2f}",
                     "(is the reference)" if e.get("reference") == k else
                     f"{kl.get('per_answer', float('nan')):.2f}" + (" (from robin-sft)" if e.get("reference") == "robin-sft" else "")])
    D["runtab"] = {"head": ["Model", "All three ± SE", "Story-words loss", "Answer tokens", "Ended", "Repeated 3-grams", "KL per answer from its reference (nats)"], "rows": rows}
    import sys
    sys.path.insert(0, HERE)
    import prose
    P = prose.build(D)
    if os.environ.get("RF_DRAFT"):   # a layout check before every run is in: missing sentences show as a marker
        import prose_text
        for k in prose_text.SENT_KEYS:
            P.setdefault(k, "[" + k + "]")
    json.dump(P, open(os.path.join(OUT, "prose.json"), "w"), indent=1, ensure_ascii=False)
    import prose_text
    if hasattr(prose_text, "sumtab"):
        D["sumtab"] = prose_text.sumtab(D, P)
    js = "// written by src/make_data.py from src/out/ and the course world; do not edit by hand\nwindow.RFD=" + json.dumps(D, separators=(",", ":")) + ";\n"
    open(os.path.join(HERE, "parts", "22_js_rf_0data.js"), "w").write(js)
    print("RFD", len(js), "bytes")


if __name__ == "__main__":
    main()
