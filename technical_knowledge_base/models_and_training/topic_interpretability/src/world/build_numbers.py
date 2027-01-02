"""build_numbers.py: condense out/*.json into out/numbers.json, the canonical numbers lessons quote. CPU, a second."""
import glob, json, os
H = os.path.dirname(os.path.abspath(__file__)); O = os.path.join(H, "out")
J = lambda f: json.load(open(os.path.join(O, f)))
n = {}
# modular addition
n["modadd"] = {os.path.basename(f)[7:-5]: J(os.path.basename(f))["summary"] for f in sorted(glob.glob(os.path.join(O, "modadd_*.json")))}
# toy superposition: features represented (column norm > 0.5) per setting, per seed; dims per feature
t = {}
for sw in ("intro", "intro_linear", "two_d"):
    d = J(f"toy_{sw}.json")
    t[sw] = dict(S=d["meta"]["S"], features_represented=[[sum(v > 0.5 for v in seed) for seed in setting] for setting in d["norms"]],
                 loss_mean=[round(sum(s) / len(s), 6) for s in d["loss"]], best_seed=d["best_seed"])
d = J("toy_dims.json"); t["dims"] = dict(p=d["meta"]["p"], dims_per_feature_mean=[round(sum(s) / len(s), 4) for s in d["dims_per_feature"]])
d = J("toy_phase.json"); t["phase"] = dict(importance_of_feature_2=d["meta"]["importance_of_feature_2"], S=d["meta"]["S"],
    regime_best_seed=[row[b] for row, b in zip(d["regime"], d["best_seed"])], regime_key=d["regime_key"], layout=d["meta"]["layout"])
n["toy"] = t
n["wired"] = J("wired.json")["zero_ablation"]
if os.path.exists(os.path.join(O, "smoke.json")):
    s = J("smoke.json"); n["smoke"] = {k: dict(sha=v["sha"], n_params=v["n_params"],
        top1={p: x["top5"][0] for p, x in v["prompts"].items()}, induction_gap=v.get("induction", {}).get("gap"),
        bridge_max_abs_logit_diff=v.get("bridge", {}).get("max_abs_logit_diff")) for k, v in s.items() if not k.startswith("_")}
    n["env"] = s.get("_env")
n["models"] = J("models.json")
# magpie: summary per run (final numbers, prefix-matching curve), corpus, tokenizer, checks, the v0 ladder's seed 0
ex = lambda f: os.path.exists(os.path.join(O, f))
if ex("magpie_summary.json"): n["magpie"] = J("magpie_summary.json")
for k, f in (("magpie_corpus", "magpie_corpus.json"), ("magpie_tokens_ts", "magpie_tokens_ts.json"), ("magpie_check", "magpie_check.json")):
    if ex(f): n[k] = J(f)
if ex("magpie_corpus.json"):
    c = n["magpie_corpus"]; n["magpie_corpus"] = {k: c[k] for k in ("docs", "tokens", "tokens_by_part", "ts_tokens_twice", "share_by_part", "ioi_names_train", "ioi_names_held", "gen_sha256")}
if ex("magpie_v0_s0_eval.json"):
    e = J("magpie_v0_s0_eval.json"); last = max(e, key=int)
    n["magpie_v0_s0_final"] = dict(step=int(last), rungs=[1, 3, 10, 30, 100], **{k: v for k, v in e[last].items() if k.startswith(("facts_t0", "two_hop"))})
if ex("magpie_variants.json"): n["magpie_variants"] = J("magpie_variants.json")
json.dump(n, open(os.path.join(O, "numbers.json"), "w"), indent=1)
print("numbers.json:", os.path.getsize(os.path.join(O, "numbers.json")), "bytes")
