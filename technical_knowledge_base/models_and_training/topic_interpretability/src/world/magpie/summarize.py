"""summarize.py: condense magpie runs into out/magpie_summary.json (CPU, a minute a run).
For each run: final training loss by part and TinyStories validation loss; at the last checkpoint, fact recall by relation
and rung (trained template 0 and held-out template 8), two-hop accuracy by rung (two-hop half and known half), indirect
object, greater-than, induction. Through training, at every checkpoint: each head's prefix-matching score (Olsson et al.:
on 16 sequences of 40 random tokens shown twice after <|endoftext|>, the attention from each token of the second copy to
the token after its first occurrence, averaged) and copying loss on the second copy; induction_step = first checkpoint
where the best head's prefix-matching score passes 0.3 (and the steps either side), plus the largest one-checkpoint jump.
Usage: python summarize.py magpie_s0 magpie_s1 ...   (reads runs/<run>/{log,eval,meta}.json and checkpoints)"""
import glob, json, os, sys
import torch
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from model import load

IT = os.environ.get("IT_WORLD", os.path.expanduser("~/kb_data/interp/world"))
HERE = os.path.dirname(os.path.abspath(__file__)); R = os.path.join(IT, "magpie", "runs")
OUT = os.path.join(HERE, "..", "out", "magpie_summary.json")

@torch.no_grad()
def prefix_matching(m, L=40, n=16):
    g = torch.Generator().manual_seed(0); r = torch.randint(300, 8192, (n, L), generator=g)
    x = torch.cat([torch.zeros(n, 1, dtype=torch.long), r, r], 1)
    names = [f"blocks.{i}.attn.hook_pattern" for i in range(m.cfg.n_layers)]
    lg, c = m.run_with_cache(x, names_filter=lambda k: k in names)
    q = torch.arange(L + 2, 2 * L + 1); k = q - L + 1                 # query in the 2nd copy -> token after its 1st occurrence
    sc = torch.stack([c[nm][:, :, q, k].mean((0, 2)) for nm in names])   # [layers, heads]
    lp = lg.log_softmax(-1)[:, :-1].gather(-1, x[:, 1:, None])[..., 0]
    return sc, (-lp[:, L + 1:]).mean().item(), (-lp[:, 1:L]).mean().item()

def one(run):
    meta = json.load(open(os.path.join(R, run, "meta.json"))); log = json.load(open(os.path.join(R, run, "log.json")))["log"]
    ev = json.load(open(os.path.join(R, run, "eval.json"))); last = str(meta["total_steps"]); e = ev[last]
    s = dict(run=run, steps=meta["total_steps"], tokens=meta["tokens"], n_params=meta["n_params"],
             final_train=[r for r in log if "loss" in r][-1], final_val_ts=[r for r in log if "val_ts" in r][-1]["val_ts"],
             facts_trained_template={k[9:]: v for k, v in e.items() if k.startswith("facts_t0_")},
             facts_held_template={k[9:]: v for k, v in e.items() if k.startswith("facts_t8_")},
             two_hop=e["two_hop_two_hop"], two_hop_all=e["two_hop_two_hop_all"], known_country_question=e["two_hop_known"],
             ioi=e["ioi"], greater_than=e["greater_than"], induction_eval=e["induction"], ts_val=e["ts_val"])
    curve = []
    for st in sorted(int(f.split("_")[-1][:-3]) for f in glob.glob(os.path.join(R, run, "ckpt_*.pt"))):
        sc, second, first = prefix_matching(load(os.path.join(R, run, f"ckpt_{st}.pt")))
        b = sc.flatten().argmax().item(); H = sc.shape[1]
        curve.append(dict(step=st, best_head=f"{b // H}.{b % H}", best_score=round(sc.max().item(), 4),
                          heads_above_0_3=int((sc > 0.3).sum()), second_copy_loss=round(second, 4), first_copy_loss=round(first, 4)))
    s["prefix_matching_curve"] = curve
    above = [c for c in curve if c["best_score"] > 0.3]
    s["induction_step"] = above[0]["step"] if above else None
    if above:
        i = curve.index(above[0]); s["induction_step_between"] = [curve[i - 1]["step"] if i else 0, above[0]["step"]]
    jumps = [(curve[i + 1]["best_score"] - curve[i]["best_score"], curve[i]["step"], curve[i + 1]["step"]) for i in range(len(curve) - 1)]
    j = max(jumps); s["largest_jump"] = dict(delta=round(j[0], 4), from_step=j[1], to_step=j[2])
    s["final_heads"] = {f"{l}.{h}": round(v, 3) for l, row in enumerate(sc.tolist()) for h, v in enumerate(row)}
    return s

if __name__ == "__main__":
    torch.set_num_threads(8)
    allr = json.load(open(OUT)) if os.path.exists(OUT) else {}
    for run in sys.argv[1:]:
        allr[run] = one(run); json.dump(allr, open(OUT, "w"), indent=1)
        x = allr[run]; print(run, x["final_val_ts"], x["facts_trained_template"]["town"], x["two_hop"], x["induction_step"], x["largest_jump"])
