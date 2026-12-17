"""make_data.py: writes parts/22_js_sf_0data.js (window.SFD) from out/ (sft_runs.py, tokens.py), out/example.json
(example.py) and the world's numbers.json and runs/robin-sft.json. Run by build.sh; stdlib only."""
import json, os

HERE = os.path.dirname(os.path.abspath(__file__))
W = os.path.normpath(os.path.join(HERE, "../../src/world"))
OUT = os.path.join(HERE, "out")
J = lambda p: json.load(open(p))
N = J(os.path.join(W, "numbers.json"))


def run(name):
    if name in ("robin-sft", "robin-base"):
        e = N["checkpoints"][name]
        r = {"all_three": e["all_three"], "word_use": e["word_use"], "heldout_loss": e["heldout_loss"],
             "answer_tokens": e["answer_tokens"], "ended": e["ended"]}
        if name == "robin-sft":
            r["answer_loss"] = N["robin_sft"]["heldout_answer_loss"]; r["final_train_loss"] = N["robin_sft"]["final_loss"]
        return r
    lg, ev = J(os.path.join(OUT, name + ".json")), J(os.path.join(OUT, f"eval_{name}.json"))
    return {"all_three": ev["all_three"], "word_use": ev["word_use"], "heldout_loss": ev["heldout_loss"],
            "answer_tokens": ev["answer_tokens"], "ended": ev["ended"], "answer_loss": lg["heldout_answer_loss"],
            "final_train_loss": lg["rows"][-1]["loss"], "steps": lg["config"]["steps"], "examples": lg["config"]["examples"],
            "wall_s": lg["wall_s"]}


RUNS = ["nomask", "ep1", "ep4", "ep8", "ep16", "lr3e-5", "lr1e-4", "lr1e-3", "n300", "n1000", "n3000", "noisy50",
        "clean6630", "replay8", "perexample", "seed1", "seed2", "nomask_s1", "nomask_s2", "rft", "rft_control", "rft_sameprompts"]


def main():
    d = {"runs": {"robin-base": run("robin-base"), "robin-sft": run("robin-sft")}}
    for r in RUNS:
        if os.path.exists(os.path.join(OUT, f"eval_{r}.json")):
            d["runs"][r] = run(r)
    sft = J(os.path.join(W, "runs/robin-sft.json"))
    d["curve"] = [[r["step"], r["loss"]] for r in sft["rows"]]
    for r in ("nomask", "ep16"):
        p = os.path.join(OUT, r + ".json")
        if os.path.exists(p):
            d["curve_" + r] = [[x["step"], x["loss"]] for x in J(p)["rows"]]
    p = os.path.join(OUT, "plain_normalised.json")
    if os.path.exists(p):
        d["plain_norm"] = {k.replace("l8-", ""): v["as is"]["other_tokens_loss"] for k, v in J(p)["models"].items()}
    for k in ("tokens.json", "example.json", "end_probs.json"):
        p = os.path.join(OUT, k)
        if os.path.exists(p):
            d[k[:-5]] = J(p)
    p = os.path.join(OUT, "rft_pool_summary.json")
    if os.path.exists(p):
        rf = J(p); d["rft_pool"] = {k: rf[k] for k in rf if k != "kept"}
    d["samples"] = {n: N["checkpoints"][n]["lesson0"][0] for n in ("robin-base", "robin-sft")}
    d["base_lesson0"] = N["checkpoints"]["robin-base"]["lesson0"]
    with open(os.path.join(HERE, "parts/22_js_sf_0data.js"), "w") as f:
        f.write("// written by src/make_data.py from src/out/ and the world's numbers.json; do not edit by hand\n")
        f.write("window.SFD=" + json.dumps(d, separators=(",", ":"), ensure_ascii=False) + ";\n")


if __name__ == "__main__":
    main()


# ---- the Advanced tab: the run table (A6) as an HTML part, and the Tulu 3 tokens for the mask widget (A1)
ROWS = [  # name, what changed, reading section
    ("robin-sft", "the canonical run (seed 0): 2 epochs, 13,259 examples, peak 3e-4", "all"),
    ("seed1", "seed 1 (example order)", "3, 5"), ("seed2", "seed 2", "3, 5"),
    ("nomask", "every target graded (no mask)", "3"), ("nomask_s1", "no mask, seed 1", "3"), ("nomask_s2", "no mask, seed 2", "3"),
    ("n300", "300 distinct examples, 828 steps", "4"), ("n1000", "1,000 distinct examples, 828 steps", "4"),
    ("n3000", "3,000 distinct examples, 828 steps", "4"), ("noisy50", "half the Words lines replaced by words the story does not use", "4"),
    ("clean6630", "the clean half only, 828 steps", "4"),
    ("lr3e-5", "peak 3e-5", "5"), ("lr1e-4", "peak 1e-4", "5"), ("lr1e-3", "peak 1e-3", "5"),
    ("perexample", "loss averaged per example, then over the batch", "5"),
    ("ep1", "1 epoch", "6"), ("ep4", "4 epochs", "6"), ("ep8", "8 epochs", "6"), ("ep16", "16 epochs", "6"),
    ("replay8", "8 windows of plain pretraining text added to each batch", "6"),
    ("rft", "from robin-sft, on its own 5,708 passing answers, peak 1e-4", "7"),
    ("rft_control", "from robin-sft, on 5,708 human demonstrations drawn at random, peak 1e-4", "7"),
    ("rft_sameprompts", "from robin-sft, on the human stories of the 5,708 prompts RFT kept, peak 1e-4", "7"),
]


def adv():
    d = {"runs": {"robin-sft": run("robin-sft")}}
    sft = J(os.path.join(W, "runs/robin-sft.json"))
    d["runs"]["robin-sft"].update(steps=828, examples=13259, wall_s=sft["wall_s"])
    for r in RUNS:
        if os.path.exists(os.path.join(OUT, f"eval_{r}.json")):
            d["runs"][r] = run(r)
    h = ['<section id="ad-runs">', '<h2>A6. Every run in this lesson</h2>',
         '<p class="lead">Extends every section: the settings and results of the 23 SFT runs, all from robin-base unless marked.</p>',
         '<p>Every run is the world\'s <code>sft.py</code> loop (imported by <code>src/sft_runs.py</code>, which reproduces robin-sft\'s weights bit for bit with no options): AdamW (0.9, 0.95), weight decay 0.1 on the matrices, clipping at 1.0, bfloat16 matrix products, 32 examples a step padded to the longest, 50 warmup steps then a cosine fall to a tenth of the peak. Each run changes one thing. The evaluation is the world\'s <code>evaluate.py</code>: 200 held-out prompts, 4 answers each at temperature 0.8, each answer with its own seed; "plain stories" is the loss on TinyStories validation (19,077 windows of 256: 4,883,712 targets); "held-out answers" the answer-only loss on the 200 held-out gold examples. Training took 5 to 92 seconds a run on one RTX 5090 (rough), evaluation about 19 seconds.</p>',
         '<div class="tw"><table class="dl-t">', '<tr><th>Run</th><th>What changed</th><th class="n">Steps</th><th class="n">All three</th><th class="n">Word use</th><th class="n">Plain stories</th><th class="n">Held-out answers</th><th class="n">Answer tokens</th><th>Section</th></tr>']
    for name, what, sec in ROWS:
        r = d["runs"].get(name)
        if not r:
            continue
        h.append(f'<tr><td><code>{name}</code></td><td>{what}</td><td class="n">{r.get("steps", 0):,}</td><td class="n">{r["all_three"]:.4f}</td>'
                 f'<td class="n">{r["word_use"]:.4f}</td><td class="n">{r["heldout_loss"]:.3f}</td><td class="n">{r["answer_loss"]:.3f}</td>'
                 f'<td class="n">{r["answer_tokens"]:.1f}</td><td>{sec}</td></tr>')
    h += ['</table></div>', '<p>robin-base, for reference: all three 0.0037, word use 0.1296, plain stories 1.372, 83.8 answer tokens. The RFT pool: robin-sft at temperature 1.0 wrote 26,518 answers (2 per training prompt, each with its own seed), 27.0% used all three, and 5,708 prompts got a kept answer (all three used, ended by itself; at most one per prompt).</p>',
          '<p class="srcs">Written by <code>src/make_data.py</code> from <code>src/out/</code> (the runs\' logs and evaluations) and the world\'s <code>numbers.json</code>; regenerate with <code>sft_runs.py all</code>.</p>', '</section>']
    open(os.path.join(HERE, "parts/36_tab_adv_b.html"), "w").write("\n".join(h) + "\n")
    ex = J(os.path.join(HERE, "inputs/example_tokens.json"))
    with open(os.path.join(HERE, "parts/37_js_adv_0data.js"), "w") as f:
        f.write("// written by src/make_data.py from src/inputs/example_tokens.json (the Alignment page's mk_lengths.py output); do not edit by hand\n")
        f.write("window.SFA=" + json.dumps([[t["t"], t["role"], t["loss"]] for t in ex["tokens"]], ensure_ascii=False) + ";\n")


adv()
