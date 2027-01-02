"""l7_ckpts.py: every head's three scores, the copy losses and the in-context learning score at every checkpoint.
Usage: python l7_ckpts.py <device> <run> ...   (runs: attn2_s0..4, magpie_s0..2). Writes ~/kb_data/interp/l7/ckpts/<run>.json,
one entry per checkpoint; a run already complete is skipped, a partial one resumes. --max-minutes stops cleanly.
Per checkpoint: prev (previous-token score, stories(200, 128)), prefix_framed (framed(100, 30)), prefix_bare (bare(100, 40)),
copying (copying_scores), copy losses on both formats, icl (ts_rows(): 3,000 rows of 256 TinyStories tokens at random places; loss on
token 200 minus token 20) and the loss at every position (icl_per_pos)."""
import sys, time
from l7lib import *

dev = sys.argv[1]; runs = [a for a in sys.argv[2:] if not a.startswith("--")]
maxmin = float(sys.argv[sys.argv.index("--max-minutes") + 1]) if "--max-minutes" in sys.argv else 1e9
t0 = time.time()
ST, FR, BA, IC = stories(200, 128).to(dev), framed(), bare(), ts_rows().to(dev)
for s in (FR, BA): s["x"] = s["x"].to(dev)
for run in runs:
    out = os.path.join(BIG, "ckpts", f"{run}.json"); res = json.load(open(out)) if os.path.exists(out) else {}
    for st in steps_of(run):
        if str(st) in res: continue
        if (time.time() - t0) / 60 > maxmin: print("stopping: time", flush=True); sys.exit(0)
        m = load(run, st, dev); e = {}
        with torch.no_grad():
            e["prev"] = prev_scores(m, ST).cpu().tolist()
            for nm, s in (("framed", FR), ("bare", BA)):
                lg, c = m.run_with_cache(s["x"], names_filter=lambda k: k.endswith("hook_pattern"))
                e["prefix_" + nm] = prefix_scores(m, s, c).cpu().tolist()
                f, sc = copy_losses(lg, s); e["loss_" + nm] = [f.mean().item(), sc.mean().item()]
                del c
            e["copying"] = copying_scores(m).tolist()
            ic = icl(m, IC); e["icl"] = ic["score"]; e["icl_per_pos"] = [round(v, 4) for v in ic["per_pos"].tolist()]
        res[str(st)] = e; dump(res, out)
        print(run, st, "prefix %.3f copy %.2f icl %.3f loss2 %.2f | %.0fs" % (max(map(max, e["prefix_framed"])), max(map(max, e["copying"])), e["icl"], e["loss_framed"][1], time.time() - t0), flush=True)
        del m
print("done", flush=True)
