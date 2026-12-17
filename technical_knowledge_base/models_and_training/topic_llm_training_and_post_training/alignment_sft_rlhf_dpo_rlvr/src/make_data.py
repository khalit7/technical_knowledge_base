"""make_data.py: writes parts/22_js_pt_0data.js (window.PTD) from this page's run outputs in out/ and the world's numbers.
Run by build.sh before assembling the page; every figure on the Reading tab reads PTD, never a number typed by hand.
Inputs: out/eval_<run>.json and out/train_<run>.json (dpo_runs.py), out/rm.json, out/heldout_pairs.json,
out/pair_stats.json (pair_stats.py), out/plain_story.json (plain_story.py), out/extras.json (extras.py), the world's runs/dpo_pairs.json and numbers.json."""
import json, os

H = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(H, "out")
WORLD = os.path.normpath(os.path.join(H, "../../src/world"))
ld = lambda f: json.load(open(os.path.join(OUT, f)))

EVALS = ["robin-sft", "robin-dpo", "seed1", "seed2", "beta0.01", "beta0.03", "beta0.3", "beta1", "noref", "ep4", "ipo", "simpo",
         "online3", "online6"]
TRAIN = ["repro", "ep4", "beta0.01", "beta1", "noref", "ipo", "simpo", "online3", "online6"]


def ev(n):
    e = ld(f"eval_{n}.json")
    keep = {k: e[k] for k in ("heldout_loss", "word_use", "all_three", "answer_tokens", "ended", "repeats")}
    keep["kl"] = e["kl_t1"]["per_answer"]; keep["kl_tok"] = e["kl_t1"]["per_token"]
    keep["kl_a3"] = e["kl_t1"]["logratio_all_three"]; keep["kl_other"] = e["kl_t1"]["logratio_not_all_three"]
    if "vs_sft" in e:
        keep["win"] = e["vs_sft"]["win_rate"]; keep["wins"] = e["vs_sft"]["wins"]; keep["ties"] = e["vs_sft"]["ties"]
        keep["losses"] = e["vs_sft"]["losses"]
        keep["by_words"] = e["vs_sft"]["decided_by_words"]; keep["by_repeats"] = e["vs_sft"]["decided_by_repeats"]
    return keep


def tr(n):
    t = ld(f"train_{n}.json")
    rows = [[r["step"], r["acc"], r["margin"], r["chosen_change"], r["rejected_change"], r["loss"]] for r in t["rows"]]
    ho = [[h["step"], h["chosen_change"], h["rejected_change"], h["acc"], h["both_fell"], h["gap_median"], h["chosen_logp"], h["rejected_logp"]]
          for h in t["heldout"]]
    out = {"rows": rows, "heldout": ho, "steps": t["config"]["steps"], "wall_s": t["wall_s"]}
    if "round_stats" in t:
        out["rounds"] = t["round_stats"]
    return out


def main():
    nums = json.load(open(os.path.join(WORLD, "numbers.json")))
    D = {"evals": {n: ev(n) for n in EVALS if os.path.exists(os.path.join(OUT, f"eval_{n}.json"))},
         "train": {n: tr(n) for n in TRAIN if os.path.exists(os.path.join(OUT, f"train_{n}.json"))},
         "pairs_world": json.load(open(os.path.join(WORLD, "runs", "dpo_pairs.json"))),
         "pair_stats": ld("pair_stats.json"), "heldout_pairs": ld("heldout_pairs.json")}
    D["pairs_world"].pop("examples", None)
    if os.path.exists(os.path.join(OUT, "rm.json")):
        rm = ld("rm.json")
        D["rm"] = {k: rm[k] for k in ("lr", "steps", "rows", "heldout_pairs", "implicit_dpo_heldout_pairs", "best_of_4", "example", "wall_s")}
    if os.path.exists(os.path.join(OUT, "plain_story.json")):
        ps = ld("plain_story.json")
        D["plain_story"] = {k.replace("l10-", ""): v["plain_story_loss"] for k, v in ps["models"].items()} if "models" in ps else ps
    if os.path.exists(os.path.join(OUT, "extras.json")):
        D["extras"] = ld("extras.json")
    D["gold_all_three"] = nums.get("instruct", {}).get("gold_all_three") if isinstance(nums.get("instruct"), dict) else None
    js = "// written by src/make_data.py from src/out/ (dpo_runs.py, pair_stats.py) and the world's runs; do not edit by hand\n"
    js += "window.PTD=" + json.dumps(D, ensure_ascii=False, separators=(",", ":")) + ";\n"
    open(os.path.join(H, "parts", "22_js_pt_0data.js"), "w").write(js)
    print("PTD", len(js), "bytes;", "evals", len(D["evals"]), "train", len(D["train"]))


if __name__ == "__main__":
    main()
