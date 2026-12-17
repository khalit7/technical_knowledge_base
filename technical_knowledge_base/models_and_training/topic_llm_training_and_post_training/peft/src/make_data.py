"""make_data.py: lesson 9's page data, from the run logs. Writes parts/22_js_lo_0data.js (window.LOD, the figures' data)
and out/page_numbers.json (every [[key]] in the parts; build.sh substitutes them). Run by build.sh; CPU only, stdlib only.

Inputs: this page's out/ (src/lora_runs.py and src/guest_mem.py), lesson 8's out/ (its full fine-tuning runs: same data,
loop and evaluation), the world's runs/ (robin-base and robin-sft). Exact decimals (Decimal, half-up) for printed numbers.
"""
import json, os
from decimal import Decimal, ROUND_HALF_UP

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "out")
L8 = os.path.normpath(os.path.join(HERE, "../../supervised_fine_tuning/src/out"))
WR = os.path.normpath(os.path.join(HERE, "../../src/world/runs"))
J = lambda *p: json.load(open(os.path.join(*p)))
ex = lambda *p: os.path.exists(os.path.join(*p))


def d(x, n):
    q = Decimal(1).scaleb(-n)
    return str(Decimal(repr(float(x))).quantize(q, rounding=ROUND_HALF_UP))


def comma(n):
    return f"{int(n):,}"


BEST_LR = "3e-3"          # chosen from the learning-rate sweep at ranks 1, 16, 64 (section 4)
RANKS = [1, 2, 4, 8, 16, 32, 64]
N = {}


def ev(name):
    """evaluation of a LoRA run (merged checkpoint l9-<name>) or a world / lesson-8 checkpoint"""
    for p in (os.path.join(OUT, f"eval_l9-{name}.json"), os.path.join(L8, f"eval_{name}.json"), os.path.join(WR, f"eval_{name}.json")):
        if os.path.exists(p):
            return json.load(open(p))
    return None


_PN8 = json.load(open(os.path.normpath(os.path.join(HERE, "../../supervised_fine_tuning/src/out/plain_normalised.json"))))["models"]
_PN9 = json.load(open(os.path.join(OUT, "plain_norm.json")))["models"] if os.path.exists(os.path.join(OUT, "plain_norm.json")) else {}


def pn(name):
    """plain-story loss without SFT's format habits: lesson 8's plain_normalised.py, 'as is' set, other_tokens_loss (each story
    alone, unchanged, no <|endoftext|> target, newline tokens left out); this lesson's out/plain_norm.json, else lesson 8's"""
    for k in ("l9-" + name, name, "l8-" + name):
        if k in _PN9:
            return _PN9[k]["other_tokens_loss"]
        if k in _PN8:
            return _PN8[k]["as is"]["other_tokens_loss"]
    return None


def run(name):
    p = os.path.join(OUT, name + ".json")
    return json.load(open(p)) if os.path.exists(p) else None


base, sft = J(WR, "eval_robin-base.json"), J(WR, "eval_robin-sft.json")
N.update(base_a3=d(base["all_three"], 3), base_a3_pct=d(100 * base["all_three"], 1), sft_a3_pct=d(100 * sft["all_three"], 1), base_pl=d(base["heldout_loss"], 3),
         sft_pl=d(sft["heldout_loss"], 3), sft_a3=d(sft["all_three"], 3), sft_file_mb=d(4 * 27435520 / 1e6, 0))   # robin-sft.pt holds fp32 weights: 4 bytes each
N["robin_states_mb"] = d(16 * 27435520 / 1e6, 0)

# section 1: memory on robin
fr, nr = run("full_repro"), run("norows_r16_lr3e-3")
N.update(full_between_gb=d(fr["mem_after_step3_gb"], 2), full_peak_gb=d(fr["peak_gb"], 2), lora_between_gb=d(nr["mem_after_step3_gb"], 3),
         lora_peak_gb=d(nr["peak_gb"], 2), between_ratio=d(fr["mem_after_step3_gb"] / nr["mem_after_step3_gb"], 1),
         act_gb=d(nr["peak_gb"] - nr["mem_after_step3_gb"], 1), full_wall=d(fr["wall_s"], 1), lora_wall=d(nr["wall_s"], 1))
sha_world = J(WR, "robin-sft.json")["weights_sha256"]
N["repro_note"] = ("the same weights, bit for bit: their sha256 equals the world's" if fr.get("weights_sha256") == sha_world
                   else f"final training loss {fr['rows'][-1]['loss']} against the world's {J(WR, 'robin-sft.json')['rows'][-1]['loss']}, the same up to the order in which gradients are summed")
per_rank = 8 * (4 * (512 + 512) + 2 * (512 + 2048))
N["per_rank"] = comma(per_rank)
N["r16_trainable"] = comma(16 * per_rank)
N["r16_trainable_pct"] = d(100 * 16 * per_rank / 27435520, 1)
N["r16_adapter_mb"] = d(2 * (16 * per_rank + 1536) / 1e6, 2)

# sections 2 to 5: LoRA runs
lr_names = {"3e-4": 3e-4, "1e-3": 1e-3, "3e-3": 3e-3, "1e-2": 1e-2, "3e-2": 3e-2}
sweep = {}
for r in (1, 16, 64):
    for k, v in lr_names.items():
        e = ev(f"r{r}_lr{k}")
        if e:
            sweep.setdefault(r, []).append([v, e["all_three"], e["heldout_loss"], e["ended"]])
full_lr = []
for k, v in (("lr3e-5", 3e-5), ("lr1e-4", 1e-4), ("robin-sft", 3e-4), ("lr1e-3", 1e-3)):
    e = ev(k)
    full_lr.append([v, e["all_three"], e["heldout_loss"], e["ended"]])
ranks = []
for r in RANKS:
    e = ev(f"r{r}_lr{BEST_LR}")
    lg = run(f"r{r}_lr{BEST_LR}")
    if e and lg:
        ranks.append({"r": r, "a3": e["all_three"], "wu": e["word_use"], "pl": e["heldout_loss"], "ended": e["ended"],
                      "tok": e["answer_tokens"], "trainable": lg["trainable"], "pn": pn(f"r{r}_lr{BEST_LR}"), "train_loss": lg["rows"][-1]["loss"],
                      "ans_loss": lg["heldout_answer_loss"]})
R = {x["r"]: x for x in ranks}
LRT = {"3e-4": "3 × 10<sup>−4</sup>", "1e-3": "10<sup>−3</sup>", "3e-3": "3 × 10<sup>−3</sup>", "1e-2": "10<sup>−2</sup>", "3e-2": "3 × 10<sup>−2</sup>"}
best_lr_txt = LRT[BEST_LR]
N["best_lr_txt"] = best_lr_txt
N["best_lr_key"] = BEST_LR
rp = ev("replay8")
N.update(replay_a3=d(rp["all_three"], 3), replay_pl=d(rp["heldout_loss"], 3))
if ranks:
    br = max(ranks, key=lambda x: x["a3"])
    N.update(best_rank=str(br["r"]), best_rank_a3=d(br["a3"], 3), best_rank_pl=d(br["pl"], 3))
if 16 in R:
    N.update(r16_a3=d(R[16]["a3"], 3), r16_pl=d(R[16]["pl"], 3), r16_a3_share=d(100 * R[16]["a3"] / sft["all_three"], 0) + "%")
for r in RANKS:
    if r in R:
        N[f"r{r}_a3"] = d(R[r]["a3"], 3); N[f"r{r}_pl"] = d(R[r]["pl"], 3); N[f"r{r}_tr"] = comma(R[r]["trainable"])
        N[f"r{r}_trl"] = d(R[r]["train_loss"], 3); N[f"r{r}_al"] = d(R[r]["ans_loss"], 3)
        N[f"r{r}_share"] = d(100 * R[r]["a3"] / sft["all_three"], 0) + "%"
        N[f"r{r}_peak"] = d(run(f"r{r}_lr{BEST_LR}")["peak_gb"], 2)
N["sft_trl"] = d(J(WR, "robin-sft.json")["rows"][-1]["loss"], 3)
N["sft_al"] = d(J(WR, "robin-sft.json")["heldout_answer_loss"], 3)
for r, pts in sweep.items():
    for v, a3, pl, en in pts:
        key = f"sw_r{r}_{[k for k, vv in lr_names.items() if vv == v][0].replace('-', 'm')}"
        N[key] = d(a3, 3); N[key + "_pl"] = d(pl, 3)
for v, a3, pl, en in full_lr:
    key = "fl_" + {3e-5: "3em5", 1e-4: "1em4", 3e-4: "3em4", 1e-3: "1em3"}[v]
    N[key] = d(a3, 3); N[key + "_pl"] = d(pl, 3)

# no chat rows
nre = J(OUT, "norows_eval_l9-r16_lr3e-3.json")
N.update(nr_a3=d(nre["all_three"], 3), nr_ended_pct=d(100 * nre["ended"], 0), nr_tok=d(nre["answer_tokens"], 0))
if 16 in R:
    N.update(r16_ended_pct=d(100 * R[16]["ended"], 0), r16_tok=d(R[16]["tok"], 0))
N["sft_ended_pct"] = d(100 * sft["ended"], 0)
N["sft_tok"] = d(sft["answer_tokens"], 0)

# seeds
seeds = [ev(f"r16_lr{BEST_LR}"), ev(f"r16_lr{BEST_LR}_s1"), ev(f"r16_lr{BEST_LR}_s2")]
if all(seeds):
    N["seed_list"] = ", ".join(d(s["all_three"], 3) for s in seeds) + " (plain-story loss " + ", ".join(d(s["heldout_loss"], 3) for s in seeds) + ")"
    N["seed_list_a3"] = ", ".join(d(s["all_three"], 3) for s in seeds)
    N["r16_a3_mean"] = d(sum(s["all_three"] for s in seeds) / 3, 3)
else:
    N["seed_list"] = "(pending)"

# targets at matched counts
tg = {}
for nm in ("t_qv_r40", "t_attn_r20", "t_mlp_r16"):
    e, lg = ev(nm), run(nm)
    if e and lg:
        tg[nm] = {"a3": e["all_three"], "pl": e["heldout_loss"], "trainable": lg["trainable"]}
        N[nm + "_a3"] = d(e["all_three"], 3); N[nm + "_pl"] = d(e["heldout_loss"], 3); N[nm + "_tr"] = comma(lg["trainable"])

for k in (0, 16, 64):
    e = ev(f"trunc{k}")
    if e:
        N[f"tr{k}"] = d(e["all_three"], 3); N[f"tr{k}_pl"] = d(e["heldout_loss"], 3)

# lesson 8's full runs for the learn-forget plane
for k in ("ep1", "ep4", "ep8"):
    e = ev(k); N["fl_" + k] = d(e["all_three"], 3); N["fl_" + k + "_pl"] = d(e["heldout_loss"], 3)
full_pts = []
for k in ("lr3e-5", "lr1e-4", "robin-sft", "lr1e-3", "ep1", "ep4", "ep8"):
    e = ev(k)
    full_pts.append({"name": k, "a3": e["all_three"], "pl": e["heldout_loss"], "pn": pn(k)})

# spectra
sp = J(OUT, "spectra.json")
med = lambda xs: sorted(xs)[len(xs) // 2] if len(xs) % 2 else (sorted(xs)[len(xs) // 2 - 1] + sorted(xs)[len(xs) // 2]) / 2
spec = {}
for nm in ("q", "k", "v", "o", "up", "down"):
    ms = [m for m in sp["matrices"] if m["name"] == nm]
    spec[nm] = {"rank90": med([m["rank90"] for m in ms]), "share": {r: med([m["share"][r] for m in ms]) for r in sp["ranks"] and ["1", "2", "4", "8", "16", "32", "64", "128", "256"]},
                "rel": med([m["rel_change"] for m in ms])}
att = [m for m in sp["matrices"] if m["name"] in ("q", "k", "v", "o")]
mlp = [m for m in sp["matrices"] if m["name"] in ("up", "down")]
N.update(sp_att_r90=d(med([m["rank90"] for m in att]), 0), sp_mlp_r90=d(med([m["rank90"] for m in mlp]), 0),
         sp_att_s16=d(100 * med([m["share"]["16"] for m in att]), 0), sp_mlp_s16=d(100 * med([m["share"]["16"] for m in mlp]), 0),
         sp_att_s1=d(100 * med([m["share"]["1"] for m in att]), 1), sp_mlp_s1=d(100 * med([m["share"]["1"] for m in mlp]), 1),
         sp_att_s64=d(100 * med([m["share"]["64"] for m in att]), 0), sp_mlp_s64=d(100 * med([m["share"]["64"] for m in mlp]), 0),
         sp_rel=d(100 * sp["all_rel_change"], 1))
N["sp_whole"] = d(100 * sp["whole_model_rel_change"], 1)
# truncation: share of the block matrices' squared change kept by the top k directions (all 512 singular values stored),
# against the share of the score gained over trunc0 (no block-matrix change)
_tot = sum(sum(x * x for x in m["sv"]) for m in sp["matrices"])
_t0 = ev("trunc0")
for k in (16, 64):
    N[f"tr{k}_share"] = d(100 * sum(sum(x * x for x in m["sv"][:k]) for m in sp["matrices"]) / _tot, 0)
    _e = ev(f"trunc{k}")
    if _e and _t0:
        N[f"tr{k}_rec"] = d(100 * (_e["all_three"] - _t0["all_three"]) / (sft["all_three"] - _t0["all_three"]), 0)
if _t0:
    N["tr0_ended"] = d(100 * _t0["ended"], 1)
# sampling noise: lesson 13 (Quantization and precision) re-sampled robin-sft's own weights with three more seed sets
_nz = J(os.path.normpath(os.path.join(HERE, "../../quantization_and_precision/src/out")), "noise.json")
_rs = [sft["all_three"]] + [x["all_three"] for x in _nz["seed_sets"]]
N["rs_list"] = ", ".join(d(x, 3) for x in _rs)
N["rs_range"] = d(max(_rs) - min(_rs), 3)
N["rs_mean"] = d(sum(_rs) / len(_rs), 3)
_ar = J(OUT, "adam_rank.json")
_lr = _ar["alpha_r"]
N["ar_drop"] = d(_lr["16"]["drop"], 4)
N["ar_drop_spread"] = d(100 * (max(v["drop"] for v in _lr.values()) / min(v["drop"] for v in _lr.values()) - 1), 0)
N["ar_full_drop"] = d(_ar["full"]["drop"], 3)
N["ar_ratio"] = d(_ar["full"]["drop"] / _lr["16"]["drop"], 0)
for k in ("1", "16", "64"):
    N[f"ar_r{k}"] = d(_ar["full"]["move"] / _lr[k]["move"], 1)
N["ar_sq1"] = d(_ar["alpha_sqrt_r"]["1"]["drop"], 3); N["ar_sq64"] = d(_ar["alpha_sqrt_r"]["64"]["drop"], 2)
q0 = [m for m in sp["matrices"] if m["key"] == "blocks.0.mix.q.weight"][0]
N.update(q0_r90=str(q0["rank90"]), q0_s16=d(100 * q0["share"]["16"], 0), q0_s1=d(100 * q0["share"]["1"], 1), q0_s64=d(100 * q0["share"]["64"], 0),
         q0_sv1=d(q0["sv"][0], 2), q0_w1=d(q0["w_sv1"], 1), q0_rel=d(100 * q0["rel_change"], 1))
ov = {}
for nm, rows in sp.get("others", {}).items():
    if rows:
        ov[nm] = {"cos": med([x["cos_full_lora"] for x in rows]), "insub": med([x["full_change_in_lora_subspace"] for x in rows]),
                  "rel": med([x["rel_change"] for x in rows])}
for nm, o in ov.items():
    k = nm.split("_")[0]
    N[f"ov_{k}_cos"] = d(o["cos"], 2); N[f"ov_{k}_insub"] = d(100 * o["insub"], 0); N[f"ov_{k}_rel"] = d(100 * o["rel"], 1)

# merge check
if ex(OUT, "mergecheck_r16_lr3e-3.json"):
    mc = J(OUT, "mergecheck_r16_lr3e-3.json")
    N.update(mc_fp32_max=f"{mc['max_logit_diff_fp32']:.1e}".replace("e-0", " × 10<sup>−").replace("e-", " × 10<sup>−") + "</sup>",
             mc_scale=d(mc["logit_mean_abs_fp32"], 1), mc_bf16_mean=d(mc["mean_logit_diff_bf16"], 3), mc_bf16_max=d(mc["max_logit_diff_bf16"], 2),
             mc_argmax=d(100 * mc["argmax_agree_bf16"], 1), mc_al_u=d(mc["answer_loss_unmerged"], 4), mc_al_m=d(mc["answer_loss_merged"], 4),
             mc_ident=str(mc["answers_identical"]), mc_diff=str(mc["answers"] - mc["answers_identical"]),
             mc_a3_u=d(mc["all_three_unmerged"], 3), mc_a3_m=d(mc["all_three_merged"], 3), mc_gap=d(abs(mc["all_three_merged"] - mc["all_three_unmerged"]), 3),
             mc_pl_u=d(mc["heldout_loss_unmerged"], 3), mc_pl_m=d(mc["heldout_loss_merged"], 3))

# model merging
mm = []
for lam, nm in ((0, "robin-base"), (0.25, "tv25"), (0.5, "tv50"), (0.75, "tv75"), (1.0, "robin-sft"), (1.25, "tv125"), (1.5, "tv150")):
    e = ev(nm)
    if e:
        mm.append({"lam": lam, "a3": e["all_three"], "pl": e["heldout_loss"], "wu": e["word_use"], "ended": e["ended"], "pn": pn(nm)})
        N["tv" + str(int(lam * 100))] = d(e["all_three"], 3); N["tv" + str(int(lam * 100)) + "_pl"] = d(e["heldout_loss"], 3)
        N["tv" + str(int(lam * 100)) + "_ended"] = d(100 * e["ended"], 0)
for nm in ("soup3", "ties3"):
    e = ev(nm)
    if e:
        N[nm] = d(e["all_three"], 3); N[nm + "_pl"] = d(e["heldout_loss"], 3)
s1, s2 = ev("seed1"), ev("seed2")
N.update(fs1=d(s1["all_three"], 3), fs2=d(s2["all_three"], 3), fs_mean=d((sft["all_three"] + s1["all_three"] + s2["all_three"]) / 3, 3),
         fs1_pl=d(s1["heldout_loss"], 3), fs2_pl=d(s2["heldout_loss"], 3))

# guest
g = J(OUT, "guest_mem.json")
G = {(r["mode"], r["batch"]): r for r in g["rows"]}
for m in ("full", "lora", "qlora"):
    N[f"g_{m}_between"] = d(G[(m, 1)]["between_steps_gb"], 2)
    N[f"g_{m}_peak1"] = d(G[(m, 1)]["peak_gb"], 2)
    N[f"g_{m}_peak4"] = d(G[(m, 4)]["peak_gb"], 2)
    N[f"g_{m}_t1"] = d(sum(G[(m, 1)]["step_s"]) / 2, 3)
    N[f"g_{m}_t4"] = d(sum(G[(m, 4)]["step_s"]) / 2, 3)
N["g_trainable"] = comma(G[("lora", 1)]["trainable"])
N["g_qlora_base"] = d(G[("qlora", 1)]["weights_loaded_gb"], 2)
N["g_qlora_slow1"] = d(100 * (sum(G[("qlora", 1)]["step_s"]) / sum(G[("lora", 1)]["step_s"]) - 1), 0)

# the runs table for Advanced A10
rows = []
def row(nm, what):
    e, lg = ev(nm), run(nm)
    if not e:
        return
    rows.append(f"<tr><td>{what}</td><td class=\"num\">{comma(lg['trainable']) if lg else '27,435,520'}</td><td class=\"num\">{d(lg['rows'][-1]['loss'], 3) if lg else ''}</td>"
                f"<td class=\"num\">{d(e['all_three'], 3)}</td><td class=\"num\">{d(e['word_use'], 3)}</td><td class=\"num\">{d(e['heldout_loss'], 3)}</td><td class=\"num\">{d(100 * e['ended'], 0)}%</td></tr>")
for r in RANKS:
    row(f"r{r}_lr{BEST_LR}", f"LoRA rank {r}, learning rate {best_lr_txt}")
for r, pts in sorted(sweep.items()):
    for k in lr_names:
        if k != BEST_LR:
            row(f"r{r}_lr{k}", f"LoRA rank {r}, learning rate {LRT[k]}")
for nm, w in (("t_qv_r40", "LoRA on q and v only, rank 40"), ("t_attn_r20", "LoRA on attention only, rank 20"), ("t_mlp_r16", "LoRA on the MLP only, rank 16"),
              (f"r16_lr{BEST_LR}_s1", "LoRA rank 16, seed 1"), (f"r16_lr{BEST_LR}_s2", "LoRA rank 16, seed 2")):
    row(nm, w)
N["runs_table"] = ("<table class=\"dl-t\"><tr><th>Run (2 epochs, robin-base start)</th><th>Trained numbers</th><th>Final training loss</th><th>All three</th><th>Word use</th>"
                   "<th>Plain-story loss</th><th>Ended by itself</th></tr>" + "".join(rows) + "</table>")

# plain-story loss without format tokens (pn): lesson 8's 'as is' other_tokens_loss; rise over robin-base = forgetting
_pnb = pn("robin-base")
_PNK = {"base": "robin-base", "sft": "robin-sft", "fl_3em5": "lr3e-5", "fl_1em4": "lr1e-4", "fl_1em3": "lr1e-3", "fl_ep1": "ep1",
        "fl_ep4": "ep4", "fl_ep8": "ep8", "replay": "replay8", "soup3": "soup3", "ties3": "ties3", "nr16_1em3": "r16_lr1e-3", "nr16_1em2": "r16_lr1e-2",
        "nr64_1em2": "r64_lr1e-2", "t_mlp": "t_mlp_r16", "t_attn": "t_attn_r20", "t_qv": "t_qv_r40"}
for r in RANKS:
    _PNK[f"r{r}"] = f"r{r}_lr{BEST_LR}"
for lam in (25, 50, 75, 125, 150):
    _PNK[f"tv{lam}"] = f"tv{lam}"
for k, nm in _PNK.items():
    v = pn(nm)
    if v is not None:
        N[k + "_pn"] = d(v, 3); N[k + "_pnr"] = d(v - _pnb, 3)
_sd = [pn(n) for n in ("robin-sft", "seed1", "seed2")]
if all(x is not None for x in _sd):
    N["sft_pn_seeds"] = ", ".join(d(x, 3) for x in _sd)
# share of the raw rise that is format: 1 - (pn rise) / (raw rise)
for k, nm, e in (("sft", "robin-sft", sft), ("r16", f"r16_lr{BEST_LR}", ev(f"r16_lr{BEST_LR}"))):
    if pn(nm) is not None:
        N[k + "_fmt_share"] = d(100 * (1 - (pn(nm) - _pnb) / (e["heldout_loss"] - base["heldout_loss"])), 0)

data = {"full_lr": full_lr, "sweep": {str(k): v for k, v in sweep.items()}, "ranks": ranks, "full_pts": full_pts,
        "sft": {"a3": sft["all_three"], "pl": sft["heldout_loss"], "pn": pn("robin-sft")}, "base": {"a3": base["all_three"], "pl": base["heldout_loss"], "pn": pn("robin-base")},
        "spec": spec, "mm": mm, "soup": {k: {"a3": ev(k)["all_three"], "pl": ev(k)["heldout_loss"], "pn": pn(k)} for k in ("soup3", "ties3") if ev(k)},
        "seeds_full": [{"a3": x["all_three"], "pl": x["heldout_loss"], "pn": pn(n)} for x, n in ((sft, "robin-sft"), (s1, "seed1"), (s2, "seed2"))],
        "guest": {m: {"between": G[(m, 1)]["between_steps_gb"], "peak1": G[(m, 1)]["peak_gb"], "peak4": G[(m, 4)]["peak_gb"]} for m in ("full", "lora", "qlora")},
        "robin_mem": {"full": [fr["mem_after_step3_gb"], fr["peak_gb"]], "lora": [nr["mem_after_step3_gb"], nr["peak_gb"]]},
        "targets": tg}
with open(os.path.join(HERE, "parts", "22_js_lo_0data.js"), "w") as f:
    f.write("// written by src/make_data.py from src/out/, lesson 8's out/ and the world's runs/; do not edit by hand\n")
    f.write("window.LOD=" + json.dumps(data, separators=(",", ":")) + ";\n")
json.dump(N, open(os.path.join(OUT, "page_numbers.json"), "w"), indent=1, sort_keys=True)
print("make_data:", len(N), "numbers,", len(ranks), "ranks,", len(mm), "merge points")
