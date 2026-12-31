"""Lesson 15's generations of sparrow, as an ordered list of jobs; each job is skipped when its output exists.
Run inside one gpu1 hold: python gen.py --budget SECONDS (stops before a job that would not fit).
Workflows (one fresh sparrow per generation, trained from scratch; _s1 = the second chain: own samples, training seed 1):
  replace (rep)      generation k trains on BUDGET tokens sampled from generation k-1 only
  accumulate (acc)   generation k trains one epoch on the real slice plus every earlier generation's samples: (k+1) x BUDGET tokens
  accumulate-subsample (sub)   the same growing pool, but only BUDGET tokens drawn from it at random (fixed compute)
  t07                replace, sampling at temperature 0.7 instead of 1.0
Generation 0 (g0) trains on the real slice real0 (BUDGET tokens of FineWeb rows). Every sample is BUDGET tokens."""
import argparse, json, subprocess, time
from common import *

B = BUDGET
J = [("train", "g0_s0", "real0", 1, 0),
     ("sample", "g0_s0", "d1", 1.0, 101),
     ("train", "rep_g1", "d1", 1, 0),
     ("pool", "pool1", ["real0", "d1"]),
     ("train", "sub_g1", "pool1", 1, 0),
     ("train", "acc_g1", "pool1", 2, 0),
     ("sample", "rep_g1", "rep_d2", 1.0, 102), ("train", "rep_g2", "rep_d2", 1, 0),
     ("sample", "sub_g1", "sub_d2", 1.0, 103), ("pool", "sub_pool2", ["real0", "d1", "sub_d2"]), ("train", "sub_g2", "sub_pool2", 1, 0),
     ("sample", "acc_g1", "acc_d2", 1.0, 104), ("pool", "acc_pool2", ["real0", "d1", "acc_d2"]), ("train", "acc_g2", "acc_pool2", 3, 0),
     ("sample", "g0_s0", "t07_d1", 0.7, 105), ("train", "t07_g1", "t07_d1", 1, 0),
     ("sample", "t07_g1", "t07_d2", 0.7, 106), ("train", "t07_g2", "t07_d2", 1, 0),
     ("sample", "rep_g2", "rep_d3", 1.0, 107), ("train", "rep_g3", "rep_d3", 1, 0),
     ("sample", "sub_g2", "sub_d3", 1.0, 108), ("pool", "sub_pool3", ["real0", "d1", "sub_d2", "sub_d3"]), ("train", "sub_g3", "sub_pool3", 1, 0),
     # second chains (expert fix list 1, A): every corpus sampled again with its own sampling seed and every model trained at
     # training seed 1, so the two-chain spread covers the chain's sampling as well as training (the Gaussian toy shows
     # chain-to-chain variation is large). Accumulate and T = 0.7 have one chain: their verdicts read "for this chain".
     ("train", "g0_s1", "real0", 1, 1),
     ("sample", "g0_s1", "d1_s1", 1.0, 201), ("train", "rep_g1_s1", "d1_s1", 1, 1),
     ("pool", "pool1_s1", ["real0", "d1_s1"]), ("train", "sub_g1_s1", "pool1_s1", 1, 1),
     ("sample", "rep_g1_s1", "rep_d2_s1", 1.0, 202), ("train", "rep_g2_s1", "rep_d2_s1", 1, 1),
     ("sample", "sub_g1_s1", "sub_d2_s1", 1.0, 203), ("pool", "sub_pool2_s1", ["real0", "d1_s1", "sub_d2_s1"]), ("train", "sub_g2_s1", "sub_pool2_s1", 1, 1),
     ("sample", "rep_g2_s1", "rep_d3_s1", 1.0, 204), ("train", "rep_g3_s1", "rep_d3_s1", 1, 1),
     ("sample", "sub_g2_s1", "sub_d3_s1", 1.0, 205), ("pool", "sub_pool3_s1", ["real0", "d1_s1", "sub_d2_s1", "sub_d3_s1"]), ("train", "sub_g3_s1", "sub_pool3_s1", 1, 1),
     # control (expert fix list 2, approved 2026-12-31): generation 0 trained on 40M and 60M real tokens (2 and 3 passes over the
     # real slice), the token counts accumulate reads at generations 1 and 2: does accumulate beat plain extra real data?
     ("train", "ctl_real40", "real0", 2, 0), ("train", "ctl_real60", "real0", 3, 0)]
LOG = os.path.join(ROOT, "jobs.jsonl")
DEADLINE = time.time() + 1380


def done(j):
    if j[0] == "train": return os.path.exists(os.path.join(ROOT, "runs", j[1], "measure.json"))
    if j[0] == "sample": return os.path.exists(tok(j[2], "idx"))
    return os.path.exists(tok(j[1], "idx"))


def estimate(j, rate):
    if j[0] == "train": return 150 + 90 * j[3]
    if j[0] == "sample": return 200      # resumable in parts of 1M tokens
    return 30


def run(j):
    t0 = time.time()
    if j[0] == "train":
        _, name, recipe, mult, seed = j
        if not os.path.exists(os.path.join(ROOT, "runs", name, "model.pt")):
            subprocess.run([sys.executable, "-B", os.path.join(WORLD_CODE, "train.py"), "--recipe", recipe, "--seed", str(seed),
                            "--tokens", str(mult * B), "--save", "--name", name], check=True)
        from measure import measure
        from collect import real_read
        r = measure(name); res = json.load(open(os.path.join(ROOT, "runs", name, "result.json")))
        r["real_tokens"] = real_read(recipe, res["data_seed"], res["tokens"])
        json.dump(r, open(os.path.join(ROOT, "runs", name, "measure.json"), "w"))
        info = dict(r)
    elif j[0] == "sample":
        from sample import write_corpus
        info = write_corpus(j[1], j[2], B, j[3], j[4], deadline=DEADLINE - 150)
        if info is None: print("sample paused at the hold's end", j, flush=True); return None
        from collect import corpus_stats
        corpus_stats(j[2])
    else:
        info = dict(pool=j[1], tokens=int(concat(j[1], j[2])))   # int: numpy int64 broke the log line (2026-12-31 holds 1 to 13)
    info.update(job=list(j), seconds=round(time.time() - t0), at=time.strftime("%F %T"))
    open(LOG, "a").write(json.dumps(info) + "\n"); print(json.dumps(info), flush=True)
    return info


def cleanup():
    """Disk guard (lead, 2026-12-31): delete a checkpoint once it is measured and every corpus it writes exists; delete a
    corpus (and its sampling parts) once its statistics are saved and every job that reads it is done; the real slice and
    the held-out slice stay. Only files under $DC_WORLD made by this list are touched."""
    import shutil
    for j in J:
        if j[0] == "train" and done(j):
            ck = os.path.join(ROOT, "runs", j[1], "model.pt")
            if os.path.exists(ck) and all(done(k) for k in J if k[0] == "sample" and k[1] == j[1]):
                os.remove(ck); print("deleted checkpoint", j[1], flush=True)
    names = {j[2] for j in J if j[0] == "sample"} | {j[1] for j in J if j[0] == "pool"}
    for n in names:
        users = [k for k in J if (k[0] == "train" and k[2] == n) or (k[0] == "pool" and n in k[2])]
        stats_ok = n.startswith(("pool", "sub_pool", "acc_pool")) or os.path.exists(os.path.join(ROOT, "corpstats", n + ".json"))
        if os.path.exists(tok(n, "bin")) and stats_ok and all(done(k) for k in users):
            os.remove(tok(n, "bin")); print("deleted corpus", n, flush=True)
            open(tok(n, "bin") + ".deleted", "w").write(time.strftime("%F %T"))
        if os.path.isdir(tok(n, "parts")) and os.path.exists(tok(n, "idx")): shutil.rmtree(tok(n, "parts"))


if __name__ == "__main__":
    p = argparse.ArgumentParser(); p.add_argument("--budget", type=float, default=1380); a = p.parse_args()
    t_end = DEADLINE = time.time() + a.budget; rate = 0
    for j in J:
        if done(j): continue
        if time.time() + estimate(j, rate) > t_end: print("stop: next job would not fit", j, flush=True); break
        if run(j) is None: break
        cleanup()
    print("left", sum(not done(j) for j in J), "jobs", flush=True)
