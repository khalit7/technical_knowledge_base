"""Write parts/22_js_ft_data.js (window.FTD, the figures' data) and data/facts.json (numbers quoted in the prose as
[[key]], filled by fill.py) from the recorded outputs in src/runs/:
  prep.json      the training documents, quality buckets and shards (runs/prep.py)
  orders.json    the read orders: buckets and shards per training batch (runs/orders.py)
  resume.json    the resume tests on CPU (runs/resume.py); resume_classic_5.0.0.json the same under datasets 5.0.0
  buffers.json   the classic and the half-flush buffer side by side (runs/buffers.py); score_stats.json (runs/score_stats.py)
  world_fineweb_seeds.json   the world's runs fineweb_s0..s2 (the seed spread of a global permutation of FineWeb rows)
  l19_<order>_s<seed>.json   this lesson's sparrow runs (runs/train_l19.py), copied from ~/kb_data/data/l19/w/runs
A run not landed yet gives "PENDING" in the prose and no curve; the build prints which. Exact decimals, half-up."""
import json, math, os, statistics, sys
from decimal import Decimal, ROUND_HALF_UP

H = os.path.dirname(os.path.abspath(__file__)); R = os.path.join(H, "..", "runs"); P = os.path.join(H, "..", "parts")
J = lambda f: json.load(open(os.path.join(R, f)))
prep, orders, resume, wseeds = J("prep.json"), J("orders.json"), J("resume.json"), J("world_fineweb_seeds.json")
seqs = J("resume_seqs.json")


def status(q):
    """One character per position of the resumed run (first part, then after the restart): s = the same id as the
    uninterrupted run at that position, o = another id read for the first time, t = an id read a second time."""
    out, seen = [], set()
    for p, x in enumerate(q["first"] + q["rest"]):
        out.append("t" if x in seen else ("s" if p < len(q["full"]) and q["full"][p] == x else "o")); seen.add(x)
    return "".join(out)


def r(x, n):
    return str(Decimal(repr(x)).quantize(Decimal(1).scaleb(-n), rounding=ROUND_HALF_UP)) if n > 0 else str(Decimal(repr(x)).quantize(Decimal(1), rounding=ROUND_HALF_UP))


def c(x):
    return f"{int(x):,}"


F = {k: v for k, v in json.load(open(os.path.join(H, "prose.json"))).items() if not k.startswith("_")}
# ---- the documents, buckets and shards
F["train_docs"] = c(prep["train_docs"]); F["train_tokens"] = c(prep["train_tokens"])
F["fw_docs"] = c(prep["fineweb_docs"]); F["fw_tokens_M"] = r(prep["fineweb_tokens"] / 1e6, 1)
F["n_buckets"] = prep["buckets"]; F["n_shards"] = prep["shards"]; F["spb"] = prep["shards_per_bucket"]
F["bucket_tokens_M"] = r(sum(prep["bucket_tokens"]) / len(prep["bucket_tokens"]) / 1e6, 1)
F["shard_docs_mean"] = c(round(sum(prep["shard_docs"]) / len(prep["shard_docs"])))
F["shard_tokens_M"] = r(sum(prep["shard_tokens"]) / len(prep["shard_tokens"]) / 1e6, 1)
F["bucket0_docs"] = c(prep["bucket_docs"][0]); F["bucket9_docs"] = c(prep["bucket_docs"][-1])
ob = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "runs", "one_bucket_global.json")))
ws = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "runs", "window_shuffle.json"))); F["bpb_n_winshuf"] = r(ws["buckets_per_batch"], 2); F["bpb_expect_32"] = r(10 * (1 - 0.9 ** 32), 2)
F["one_glob_single_doc"] = sum(1 for x in ob["docs_in_one_bucket_batches"] if x == 1); F["one_glob_max_docs"] = ob["max_docs_in_one_bucket_batch"]
F["bucket0_docs_pct"] = r(100 * prep["bucket_docs"][0] / prep["train_docs"], 0); F["bucket9_docs_pct"] = r(100 * prep["bucket_docs"][-1] / prep["train_docs"], 0)
F["edge9_lo"] = r(prep["score_edges"][9][0], 3); F["edge0_hi"] = r(prep["score_edges"][0][1], 5)
F["held_bytes_k"] = "200"
steps = orders["_meta"]["steps"]; F["steps"] = c(steps); F["step_tokens"] = c(orders["_meta"]["step_tokens"])
F["steps_per_bucket"] = c(round(steps / prep["buckets"]))
F["steps_per_shard"] = c(round(steps / prep["shards"]))
for k, name in (("sorted", "sorted"), ("shardonly", "shardonly"), ("buf1k", "buf"), ("buf1k_rr", "bufrr"), ("global", "glob")):
    o = orders[k]
    F[f"bpb_n_{name}"] = r(o["buckets_per_batch"], 2); F[f"spb_n_{name}"] = r(o["shards_per_batch"], 2)
    F[f"one_{name}"] = c(o["one_bucket_batches"]); F[f"tv_{name}"] = r(o["tv_mean"], 2)
F["docs_per_batch"] = c(round(prep["train_docs"] / steps)); F["doc_tokens_mean"] = c(round(prep["train_tokens"] / prep["train_docs"]))
# ---- the two buffer shuffles side by side (runs/buffers.py, the real library: classic = datasets 5.0.0, half = 5.2.0)
bf = J("buffers.json"); ss = J("score_stats.json"); rc = J("resume_classic_5.0.0.json")
F["cl_bpb"] = r(bf["5.0.0_k1_s0"]["buckets_per_batch"], 2); F["cl_one"] = c(bf["5.0.0_k1_s0"]["one_bucket_batches"])
F["cl_spb"] = r(bf["5.0.0_k1_s0"]["shards_per_batch"], 2); F["cl_bpb_rr"] = r(bf["5.0.0_k10_s0"]["buckets_per_batch"], 2)
F["cl_bpb_s1"] = r(bf["5.0.0_k1_s1"]["buckets_per_batch"], 2); F["hf_bpb_s1"] = r(bf["5.2.0_k1_s1"]["buckets_per_batch"], 2)
assert bf["5.2.0_k1_s0"]["equals_order_buf1k"] and r(bf["5.2.0_k1_s0"]["buckets_per_batch"], 2) == F["bpb_n_buf"]
F["cl_lost"] = c(rc["hf_shuffle_1"]["never_read"]); F["cl_one_rr"] = c(bf["5.0.0_k10_s0"]["one_bucket_batches"]); F["cl_spb_rr"] = r(bf["5.0.0_k10_s0"]["shards_per_batch"], 2)
F["cl_tv"] = r(bf["5.0.0_k1_s0"]["tv"], 2); F["cl_tv_rr"] = r(bf["5.0.0_k10_s0"]["tv"], 2); F["cl_same"] = c(rc["hf_shuffle_1"]["next_same_position"]); F["cl_same_rr"] = c(rc["hf_shuffle"]["next_same_position"]); F["cl_twice"] = c(rc["hf_shuffle_1"]["read_twice"]); F["cl_twice_rr"] = c(rc["hf_shuffle"]["read_twice"]); F["cl_lost_rr"] = c(rc["hf_shuffle"]["never_read"])
F["shard_docs_min"] = c(ss["shard_docs_min"]); F["shard_docs_max"] = c(ss["shard_docs_max"])
b9 = ss["buckets"][9]; F["b9_mean"] = r(b9["mean"], 2); F["b9_median"] = r(b9["median"], 2); F["b9_max"] = r(b9["max"], 1)
F["share_above_02"] = r(100 * ss["share_above_0.2"], 1)
# why one shard at a time still gives more than one shard per batch: an example can outlive its shard in the buffer.
# classic: each read replaces one random slot, so an example survives S more reads with probability (1 - 1/B)^S;
# half flush: a flush every B/2 reads keeps a random half, so it survives S reads with probability 0.5^(S / (B/2)).
Sm, Bf = sum(prep["shard_docs"]) / len(prep["shard_docs"]), 1000
F["surv_cl"] = r(100 * (1 - 1 / Bf) ** Sm, 1); F["surv_hf"] = r(100 * 0.5 ** (Sm / (Bf / 2)), 1)
# ten shards drawn at random from 80 (8 per bucket) cover on average 10 * (1 - C(72,10)/C(80,10)) buckets
from math import comb
F["exp_buckets_10"] = r(10 * (1 - comb(80 - prep["shards_per_bucket"], 10) / comb(80, 10)), 1)
# ---- resume tests
m = resume["_meta"]
F["rs_N"] = c(m["N"]); F["rs_shards"] = m["shards"]; F["rs_k"] = c(m["k"]); F["rs_next"] = c(m["next"]); F["rs_sh"] = c(m["N"] // m["shards"])
F["rs_torch"] = m["torch"].split("+")[0]; F["rs_torchdata"] = m["torchdata"].split("+")[0]; F["rs_datasets"] = m["datasets"]
for name, v in resume.items():
    if name == "_meta": continue
    if "error" in v:
        F[f"rs_{name}_same"] = F[f"rs_{name}_twice"] = F[f"rs_{name}_never"] = "fails"; F[f"rs_{name}_err"] = v["error"].split(": ")[0]
    else:
        F[f"rs_{name}_same"] = c(v["next_same_position"]); F[f"rs_{name}_twice"] = c(v["read_twice"]); F[f"rs_{name}_never"] = c(v["never_read"])
F["rs_lost_hf"] = c(resume["hf_shuffle"]["never_read"]); F["rs_readahead"] = c(m["k"] + resume["hf_shuffle"]["never_read"])
F["rs_lost_sdl1"] = c(resume["sdl_hf_shuffle_1"]["never_read"])
F["rs_twice_same"] = c(resume["restart_same"]["read_twice"]); F["rs_twice_new"] = c(resume["restart_new"]["read_twice"])
F["rs_never_new"] = c(resume["restart_new"]["never_read"]); F["rs_remaining"] = c(m["N"] - m["k"])
F["rs_next_same_hf"] = c(resume["hf_shuffle"]["next_same_position"])
# ---- the world's seeds of a global permutation of FineWeb rows (the spread and the noise floor)
MAIN = [("bpb_c4_domains", "C4 bits per byte", None, 0.0114), ("hellaswag_acc", "HellaSwag", 0.25, 0.0015),
        ("arc_easy_acc", "ARC-Easy", 0.25, 0.0041), ("piqa_acc", "PIQA", 0.5, 0.0033), ("sciq_acc", "SciQ", 0.25, 0.0053)]
CONTRAST = [("bpb_wikipedia", "Wikipedia bits per byte", None, 0.0139), ("bpb_fineweb_edu", "FineWeb-Edu bits per byte", None, 0.0102)]
for key, *_ in MAIN + CONTRAST:
    v = [wseeds[f"fineweb_s{s}"]["final"][key] for s in (0, 1, 2)]
    F["w_" + key] = r(v[0], 4); F["w_sd_" + key] = r(statistics.stdev(v), 4)
F["c4_three_spreads"] = r(3 * statistics.stdev([wseeds[f"fineweb_s{s}"]["final"]["bpb_c4_domains"] for s in (0, 1, 2)]), 3)
# ---- this lesson's sparrow runs
ARMS = [("sorted", "a"), ("buf1k", "b"), ("global", "c")]
runs, pending = {}, []
for arm, _ in ARMS:
    for s in (0, 1):
        f = os.path.join(R, f"l19_{arm}_s{s}.json")
        if os.path.exists(f): runs[f"{arm}_s{s}"] = json.load(open(f))
        elif s == 0: pending.append(arm)


def fin(arm, key):
    xs = [runs[f"{arm}_s{s}"]["final"][key] for s in (0, 1) if f"{arm}_s{s}" in runs]
    return xs


rows = {}
for key, label, chance, floor in MAIN + CONTRAST:
    for arm, letter in ARMS:
        xs = fin(arm, key)
        F[f"{letter}_{key}"] = r(statistics.mean(xs), 4) if xs else "PENDING"
    xa, xc = fin("sorted", key), fin("global", key)
    for other, letter in (("sorted", "a"), ("buf1k", "b")):
        xo = fin(other, key)
        if xo and xc:
            # pooled spread of the two arms; an arm with one seed contributes nothing; never below the floor
            ss = sum((x - statistics.mean(xo)) ** 2 for x in xo) + sum((x - statistics.mean(xc)) ** 2 for x in xc)
            dof = len(xo) - 1 + len(xc) - 1
            pooled = math.sqrt(ss / dof) if dof > 0 else 0.0
            sd = max(pooled, floor); d = statistics.mean(xo) - statistics.mean(xc)
            F[f"d_{letter}c_{key}"] = r(d, 4); F[f"z_{letter}c_{key}"] = r(abs(d) / sd, 1)
            F[f"sd_{letter}c_{key}"] = r(sd, 4); F[f"v_{letter}c_{key}"] = "cannot tell" if abs(d) / sd < 3 else ("worse" if (d > 0) == key.startswith("bpb") else "better")
        else:
            for p in ("d", "z", "sd", "v"): F[f"{p}_{letter}c_{key}"] = "PENDING"
# SciQ read with care: against the world's three-seed mean, and the test's own sampling noise (1,000 questions)
if "sorted_s0" in runs and "global_s0" in runs and "buf1k_s0" in runs:
    wm = statistics.mean(wseeds[f"fineweb_s{k}"]["final"]["sciq_acc"] for k in (0, 1, 2)); F["w_sciq_mean"] = r(wm, 3)
    F["sciq_wz_a"] = r(abs(statistics.mean(fin("sorted", "sciq_acc")) - wm) / 0.0053, 1); F["sciq_wz_b"] = r(abs(fin("buf1k", "sciq_acc")[0] - wm) / 0.0053, 1)
    n_q = 1000; se_d = math.sqrt(2 * wm * (1 - wm) / n_q); F["sciq_n"] = c(n_q); F["sciq_se_d"] = r(se_d, 3)
    F["sciq_se_ratio_a"] = r(abs(statistics.mean(fin("sorted", "sciq_acc")) - fin("global", "sciq_acc")[0]) / se_d, 1)
    F["sciq_se_ratio_b"] = r(abs(fin("buf1k", "sciq_acc")[0] - fin("global", "sciq_acc")[0]) / se_d, 1)
    F["sciq_w_each"] = ", ".join(r(wseeds[f"fineweb_s{k}"]["final"]["sciq_acc"], 3) for k in (0, 1, 2))
# the 95% range of a standard deviation from 3 values (2 degrees of freedom): chi-square with 2 df has quantiles -2 ln(p)
F["sd3_lo"] = r(math.sqrt(2 / (-2 * math.log(0.025))), 2); F["sd3_hi"] = r(math.sqrt(2 / (-2 * math.log(0.975))), 1)
if "sorted_s1" in runs: F["n_seeds_a"] = "it was under 3 spreads with one seed, so (a) ran 2 seeds"
elif "sorted_s0" in runs and "global_s0" in runs:
    F["n_seeds_a"] = "PENDING (under 3 spreads: the second seed is queued)" if float(F["z_ac_bpb_c4_domains"]) < 3 else "not needed, (a) ran 1 seed"
else: F["n_seeds_a"] = "PENDING"
# determinism check: arm (c) is the world's fineweb_s0 order with the same weight seed
if "global_s0" in runs:
    # losses at the steps both logged, and the final evaluations; the epochs field and the evaluation steps differ by design
    wl, cl = dict(map(tuple, wseeds["fineweb_s0"]["losses"])), dict(map(tuple, runs["global_s0"]["losses"]))
    both = sorted(set(wl) & set(cl)); same_l = all(wl[t] == cl[t] for t in both)
    same_f = all(runs["global_s0"]["final"][k] == wseeds["fineweb_s0"]["final"][k] for k, *_ in MAIN + CONTRAST)
    F["c_equals_world"] = (f"identical (training loss at all {len(both):,} logged steps and the final evaluations)" if same_l and same_f
                           else f"not identical (training loss equal at {sum(wl[t] == cl[t] for t in both):,} of {len(both):,} logged steps; final evaluations {'equal' if same_f else 'different'})")
else:
    F["c_equals_world"] = "PENDING"
# per-bucket bits per byte at the end, and the train loss at bucket boundaries
pb = {}
for name, run in runs.items():
    pb[name] = dict(final=[run["final"].get(f"bpb_bucket_{b}") for b in range(10)],
                    evals=[[e["step"]] + [e.get(f"bpb_bucket_{b}") for b in range(10)] for e in run["evals"]],
                    losses=run["losses"])
for arm, letter in ARMS:
    if f"{arm}_s0" in runs:
        v = pb[f"{arm}_s0"]["final"]
        F[f"{letter}_b0"] = r(v[0], 3); F[f"{letter}_b9"] = r(v[9], 3); F[f"{letter}_bmean"] = r(sum(v) / 10, 3)
    else:
        for x in ("b0", "b9", "bmean"): F[f"{letter}_{x}"] = "PENDING"
if "sorted_s0" in runs and "global_s0" in runs:
    a, g = pb["sorted_s0"]["final"], pb["global_s0"]["final"]
    diff = [x - y for x, y in zip(a, g)]
    F["ac_b0_diff"] = r(diff[0], 3); F["ac_b9_diff"] = r(diff[9], 3)
    F["ac_worse_buckets"] = sum(1 for d in diff if d > 0)
    # loss jump at bucket boundaries in arm (a): mean loss of the 50-step block after a boundary minus the one before
    L = dict((s, l) for s, l in runs["sorted_s0"]["losses"])
    fs = orders["sorted"]["first_step_of_bucket"]
    jumps = []
    for b in range(1, 10):
        st = int(fs[str(b)]); before = max(s for s in L if s <= st); after = min(s for s in L if s > st + 50)
        jumps.append(L[after] - L[before])
    F["jump_mean"] = r(sum(jumps) / len(jumps), 3); F["jump_max"] = r(max(jumps), 3); F["jump_min"] = r(min(jumps), 3)
    F["jumps_up"] = sum(1 for j in jumps if j > 0)
    # the same 50-step blocks in arm (c), whose batches are mixed: what the loss does at those steps without a change of text
    LC = dict((s, l) for s, l in runs["global_s0"]["losses"]); jc = []
    for b in range(1, 10):
        st = int(fs[str(b)]); before = max(s for s in L if s <= st); after = min(s for s in L if s > st + 50)
        jc.append(LC[after] - LC[before])
    F["jumpc_mean"] = r(sum(jc) / 9, 3); F["jumpc_min"] = r(min(jc), 3); F["jumpc_max"] = r(max(jc), 3)
    F["jumps_below_c"] = sum(1 for x, y in zip(jumps, jc) if x < y)
    F["jump_last"] = r(jumps[-1], 3); F["jumpc_last"] = r(jc[-1], 3)
    F["a_final_loss"] = r(runs["sorted_s0"]["losses"][-1][1], 2); F["c_final_loss"] = r(runs["global_s0"]["losses"][-1][1], 2)
    F["jumps_more_c"] = sum(1 for x, y in zip(jumps, jc) if x < y)
    F["jump_mean8"] = r(sum(jumps[:8]) / 8, 3); F["jumpc_mean8"] = r(sum(jc[:8]) / 8, 3)
    # how much (c)'s own 50-step blocks move between neighbours (its batches are mixed, so this is the noise of a block)
    cl = [l for _, l in runs["global_s0"]["losses"]]; F["c_block_move"] = r(statistics.mean(abs(x - y) for x, y in zip(cl[1:], cl[:-1])), 2)
    # (c)'s change over the same gap as the boundary test (the logged block after minus the one two positions before): its spread is the wobble
    cidx = {st: i for i, (st, _) in enumerate(runs["global_s0"]["losses"])}
    gaps = []
    for b in range(1, 10):
        st = int(fs[str(b)]); before = max(x for x in L if x <= st); after = min(x for x in L if x > st + 50)
        gaps.append(cidx[after] - cidx[before])
    F["gap_blocks"] = sorted(set(gaps))[0] if len(set(gaps)) == 1 else "/".join(str(x) for x in sorted(set(gaps)))
    gk = max(set(gaps), key=gaps.count)
    # measured from the first boundary on (before it the loss still falls steeply for every order)
    i0 = min(cidx[max(x for x in L if x <= int(fs["1"]))], len(cl))
    wob = statistics.stdev(cl[i + gk] - cl[i] for i in range(i0, len(cl) - gk))
    F["n_wob"] = c(len(range(i0, len(cl) - gk)))
    F["c_gap_sd"] = r(wob, 3); F["wob_from_step"] = c(runs["global_s0"]["losses"][i0][0])
    F["c_block_move1"] = r(statistics.mean(abs(cl[i + 1] - cl[i]) for i in range(i0, len(cl) - 1)), 3)
    # a gap between two runs: if (a)'s blocks wobble like (c)'s, the difference has sd sqrt(2) x (c)'s (the course rule)
    thr = math.sqrt(2) * wob; F["bd_thr"] = r(thr, 3); F["c_gap_sd"] = r(wob, 4)
    for b in range(1, 10):
        d = jumps[b - 1] - jc[b - 1]
        F[f"bd_a{b}"] = r(jumps[b - 1], 3); F[f"bd_c{b}"] = r(jc[b - 1], 3); F[f"bd_d{b}"] = r(d, 3)
        F[f"bd_r{b}"] = r(abs(d) / thr, 1)
        F[f"bd_p{b}"] = ("(a) falls more" if d < 0 else "(a) falls less") if abs(d) / thr >= 3 else "cannot tell"
    F["bd_pass_list"] = ", ".join(str(b) for b in range(1, 10) if abs(jumps[b - 1] - jc[b - 1]) / thr >= 3)
    F["bd_max_other"] = r(max(abs(jumps[b - 1] - jc[b - 1]) / thr for b in range(1, 9)), 1)
    gmean = statistics.mean(cl[i + gk] - cl[i] for i in range(i0, len(cl) - gk)); F["c_gap_mean"] = r(gmean, 3)
    F["c_rise_max_sd"] = r(max((x - gmean) / wob for x in jc[4:7]), 1)
    F["bd_less_list"] = ", ".join(str(b) for b in range(1, 10) if jumps[b - 1] - jc[b - 1] > 0)
    F["c_block_move_late"] = r(statistics.mean(abs(x - y) for x, y in zip(cl[len(cl)//2 + 1:], cl[len(cl)//2:-1])), 2)
    # per bucket with the two-seed mean of (a), each difference against C4's floor (lead ruling: no floor per bucket)
    am = [statistics.mean(pb[f"sorted_s{k}"]["final"][i] for k in (0, 1) if f"sorted_s{k}" in pb) for i in range(10)]
    dm = [x - y for x, y in zip(am, g)]; F["n_a_seeds_bucket"] = sum(1 for k in (0, 1) if f"sorted_s{k}" in pb)
    F["acm_b0_diff"] = r(dm[0], 3); F["acm_b9_diff"] = r(abs(dm[9]), 3); F["acm_b0_z"] = r(abs(dm[0]) / 0.0114, 1); F["acm_b9_z"] = r(abs(dm[9]) / 0.0114, 1)
    F["acm_pass"] = sum(1 for d in dm if abs(d) / 0.0114 >= 3)
    bb = pb["buf1k_s0"]["final"] if "buf1k_s0" in pb else None
    if bb:
        db = [x - y for x, y in zip(bb, g)]; F["bc_bucket_min"] = r(min(db), 3); F["bc_bucket_max"] = r(max(db), 3); F["bc_bucket_zmax"] = r(max(abs(d) for d in db) / 0.0114, 1)
    F["a_b3"] = r(a[3], 3); F["a_b4"] = r(a[4], 3); F["c_b3"] = r(g[3], 3); F["c_b2"] = r(g[2], 3); F["c_b4"] = r(g[4], 3); F["c_b0"] = r(g[0], 3); F["c_b9"] = r(g[9], 3); F["c_b8"] = r(g[8], 3); F["c_b5"] = r(g[5], 3); F["c_bucket_list"] = ", ".join(f"{x:.3f}" for x in g)
    F["am_b0"] = r(am[0], 3); F["am_b9"] = r(am[9], 3)
    F["b9_gap_pct"] = r(100 * (g[9] - a[9]) / g[9], 1)
    F["loss_gap_pct"] = r(100 * (runs["global_s0"]["losses"][-1][1] - runs["sorted_s0"]["losses"][-1][1]) / runs["global_s0"]["losses"][-1][1], 0)
else:
    for x in ("ac_b0_diff", "ac_b9_diff", "ac_worse_buckets", "jump_mean", "jump_max", "jump_min", "jumps_up", "jumpc_mean", "jumpc_min", "jumpc_max", "jumps_below_c", "jump_last", "jumpc_last", "a_final_loss", "c_final_loss"): F[x] = "PENDING"

FTD = dict(prep=dict(bucket_tokens=prep["bucket_tokens"], bucket_docs=prep["bucket_docs"], edges=prep["score_edges"],
                     score_mean=prep["score_mean"], shards=prep["shards"], spb=prep["shards_per_bucket"]),
           orders={k: dict(bpb=v["buckets_per_batch"], spb=v["shards_per_batch"], tv=v["tv_mean"], hist=v["buckets_per_batch_hist"],
                           first=v["first_step_of_bucket"], at=v["bucket_at_step"], first400=v["first_400"])
                   for k, v in orders.items() if k != "_meta"},
           bmean={arm: [statistics.mean(pb[f"{arm}_s{k}"]["final"][i] for k in (0, 1) if f"{arm}_s{k}" in pb) for i in range(10)]
                  for arm, _ in ARMS if f"{arm}_s0" in pb},
           steps=steps, resume={k: v for k, v in resume.items()}, runs=pb,
           rseq={k: dict(status=status(v), never=len(set(v["full"]) - set(v["first"]) - set(v["rest"]))) for k, v in seqs.items()},
           world={f"fineweb_s{s}": dict(final={k: wseeds[f"fineweb_s{s}"]["final"][k] for k, *_ in MAIN + CONTRAST}) for s in (0, 1, 2)},
           main=[dict(key=k, label=l, chance=ch, floor=fl) for k, l, ch, fl in MAIN],
           finals={name: {k: run["final"][k] for k, *_ in MAIN + CONTRAST} for name, run in runs.items()})
FTD["s7"] = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "runs", "s7_example.json")))
with open(os.path.join(P, "22_js_ft_data.js"), "w") as f:
    f.write("// written by src/data/make_page_data.py from src/runs/*.json; do not edit by hand\nwindow.FTD=" + json.dumps(FTD, separators=(",", ":")) + ";\n")
json.dump(F, open(os.path.join(H, "facts.json"), "w"), indent=0, sort_keys=True)
if pending: print("make_page_data: runs pending:", ", ".join(pending), file=sys.stderr)
