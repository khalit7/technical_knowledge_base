"""make_l0_data.py: writes ../parts/22_js_l0_data.js (window.L0D), every number lesson 0's figures draw, from
  ../world/numbers.json and ../world/published.json (the world's canonical numbers, by key),
  ../world/runs/naive_hf.json (the static batch's run; its lengths regenerated from the run's own seeds),
  out/l0_runs.json (this lesson's runs: l0_runs.py).
Run with the repo's Python (no GPU):  python3 make_l0_data.py
"""
import hashlib, json, os, random, statistics as st
HERE = os.path.dirname(os.path.abspath(__file__))
W = os.path.join(HERE, "..", "world")
N = json.load(open(os.path.join(W, "numbers.json")))
P = json.load(open(os.path.join(W, "published.json")))
NV = json.load(open(os.path.join(W, "runs", "naive_hf.json")))["models"]["Qwen/Qwen2.5-7B-Instruct"]
R = json.load(open(os.path.join(HERE, "out", "l0_runs.json")))


def n(key):                     # numbers.json is flat: {"<key>": {"value": ..., "unit": ..., "source": ...}}
    return N[key]["value"]


def seed_for(*parts):          # the world's seed rule (serve_lib.seed_for), so the static batch's lengths are the run's
    return int(hashlib.sha256("/".join(map(str, parts)).encode()).hexdigest()[:8], 16)


def med(v):
    return round(st.median(v), 3)


D = {}
D["desk"] = {"floor_ms": n("model.7B.floor_ms"), "multiplied_gb": n("model.7B.multiplied_gb"),
             "input_table_gb": n("model.7B.input_table_gb"), "params": n("model.7B.params_check"),
             "kv_bytes": n("model.7B.kv_bytes_per_token"), "ready_s": n("vllm.sweep.server.ready_s"),
             "weights_gib": n("vllm.sweep.server.weights_gib"), "kv_tokens": n("vllm.sweep.server.kv_tokens"),
             "dram_gbps": 1684, "matmul_tflops": 220.7}
one_ttft, one_q, one_pf = n("vllm.one.ttft_ms.median"), n("vllm.one.phase.request_queue_time_seconds_mean_ms"), \
    n("vllm.one.phase.request_prefill_time_seconds_mean_ms")
D["one"] = {"ttft": one_ttft, "queue": one_q, "prefill": one_pf, "front": round(one_ttft - one_q - one_pf, 3),
            "decode": n("vllm.one.phase.request_decode_time_seconds_mean_ms"), "tpot": n("vllm.one.tpot_ms.median"),
            "e2e": n("vllm.one.e2e_ms.median"), "tok_s": n("vllm.one.out_tok_s"),
            "template_ms": n("vllm.one.template_tokenize_ms_client")}
D["naive"] = {"tpot": n("naive.7B.tpot_ms"), "ttft": n("naive.7B.ttft_ms"), "e2e": round(NV["batch1"]["e2e_s"]["median"] * 1e3, 1),
              "tok_s": round(NV["batch1"]["tok_s"], 1), "floor_fraction": n("naive.7B.floor_fraction"),
              "desk_fraction": n("vllm.floor_fraction_c1")}

# the polar-bear request (this lesson's run): content from the desk's first repeat, times as medians of 3 repeats
c = R["cpu"]
vt, nt = R["vllm"]["trace"], R["naive"]["trace"]
xs = [r["server"]["x_timing"] for r in nt]
D["trace"] = {"prompt": R["prompt"]["prompt"], "template": c["template_text"], "pieces": c["pieces"], "ids": c["prompt_ids"],
              "prompt_tokens": c["prompt_tokens"], "answer": vt[0]["text"], "raw_first": vt[0]["raw_first"][:4],
              "raw_last": vt[0]["raw_last"],
              "desk": {"ttft": med([r["ttft_ms"] for r in vt]), "tpot": med([r["tpot_ms"] for r in vt]),
                       "e2e": med([r["e2e_ms"] for r in vt]), "tokens": vt[0]["completion_tokens"],
                       "chunk_ms": vt[0]["chunk_ms"]},
              "naive": {"ttft": med([r["ttft_ms"] for r in nt]), "tpot": med([r["tpot_ms"] for r in nt]),
                        "e2e": med([r["e2e_ms"] for r in nt]), "tokens": nt[0]["completion_tokens"],
                        "parse": med([x["parsed"] for x in xs]), "template": med([x["templated"] - x["parsed"] for x in xs]),
                        "tokenize": med([x["tokenized"] - x["templated"] for x in xs]),
                        "queue": med([x["start"] - x["queued"] for x in xs]),
                        "detok_per_token": med([r["server"]["detok_ms_total"] / r["completion_tokens"] for r in nt]),
                        "detok_total": med([r["server"]["detok_ms_total"] for r in nt])}}


def two(srv):
    reps = R[srv]["two"]
    o = {}
    for k in "AB":
        o[k] = {"sent": med([r[k]["sent_ms"] for r in reps]), "ttft": med([r[k]["ttft_ms"] for r in reps]),
                "e2e": med([r[k]["e2e_ms"] for r in reps]), "tpot": med([r[k]["tpot_ms"] for r in reps])}
        if srv == "naive":
            o[k]["wait"] = med([r[k]["server"]["x_timing"]["start"] - r[k]["server"]["x_timing"]["queued"] for r in reps])
    return o


D["two"] = {"naive": two("naive"), "desk": two("vllm")}
# the step in which B joins A on the desk: A's one long gap between tokens (it ends with A's next token and B's first)
def join(r):
    a = [t + r["A"]["sent_ms"] for t in r["A"]["chunk_ms"]]; g = [y - x for x, y in zip(a, a[1:])]; i = max(range(len(g)), key=g.__getitem__)
    return g[i], a[i] - r["B"]["sent_ms"], sorted(g)[len(g) // 2]
J = [join(r) for r in R["vllm"]["two"]]
D["two"]["desk"]["join_gap"] = med([j[0] for j in J])        # ms, the 513-row step (B's 512 prompt tokens + A's 1 decode token)
D["two"]["desk"]["join_wait"] = med([j[1] for j in J])       # ms from B's send to the start of that step
D["two"]["desk"]["gap_median"] = med([j[2] for j in J])
# arithmetic per token at the measured matmul rate (world/README.md counting rule: 2 FLOPs per multiplied weight).
# A decode token runs every multiplied weight (14.14 GB = 7.07 G weights, output layer included); a prompt token skips the
# output layer (same size as the input table, 1.09 GB) except at the prompt's last position.
dg, tg = D["desk"]["multiplied_gb"], D["desk"]["input_table_gb"]
D["desk"]["gflop_decode"] = dg; D["desk"]["gflop_prompt"] = dg - tg
D["desk"]["ms_decode_tok"] = dg / D["desk"]["matmul_tflops"]; D["desk"]["ms_prompt_tok"] = (dg - tg) / D["desk"]["matmul_tflops"]
D["desk"]["cross_decode"] = D["desk"]["floor_ms"] / D["desk"]["ms_decode_tok"]
D["desk"]["cross_prompt"] = D["desk"]["floor_ms"] / D["desk"]["ms_prompt_tok"]
D["desk"]["join_arith_ms"] = 512 * D["desk"]["ms_prompt_tok"] + D["desk"]["ms_decode_tok"]

# the static batch of 8 (the 7B, HF generate): lengths regenerated from the run's seed and checked against the run
r2 = random.Random(seed_for("naive", "Qwen/Qwen2.5-7B-Instruct", "static", 8))
plens, olens = [r2.randint(32, 512) for _ in range(8)], [r2.randint(16, 256) for _ in range(8)]
s8 = NV["static8"]
assert sum(olens) == s8["useful_out_tokens"] and max(olens) == s8["longest_out"] and max(plens) == s8["longest_prompt"]
D["static8"] = {"olens": olens, "plens": plens, "e2e": round(s8["e2e_s"]["median"] * 1e3, 1),
                "step": round(s8["e2e_s"]["median"] * 1e3 / max(olens), 2), "waste": n("naive.7B.static8.out_slot_waste"),
                "pad_waste": n("naive.7B.static8.prompt_pad_waste"), "useful_tok_s": n("naive.7B.static8.useful_tok_s"),
                "uniform_tok_s": n("naive.7B.uniform8.tok_s"), "wait": round(s8["mean_wait_for_others_s"], 3)}
s64 = NV["static64"]
D["static64"] = {"waste": n("naive.7B.static64.out_slot_waste"), "pad_waste": n("naive.7B.static64.prompt_pad_waste"),
                 "useful_tok_s": n("naive.7B.static64.useful_tok_s"), "uniform_tok_s": n("naive.7B.uniform64.tok_s"),
                 "uniform_e2e": round(NV["uniform64"]["e2e_s"]["median"], 3), "wait": round(s64["mean_wait_for_others_s"], 2)}

# the desk with many users: the sweep (vLLM, 512 in, 256 out, closed loop); the 1-user point from the one-request run
users = [1, 4, 16, 64, 256, 512]
pts = []
for u in users:
    if u == 1:
        pts.append([1, round(D["one"]["tok_s"], 1), D["one"]["tpot"]])
    else:
        pts.append([u, round(n(f"vllm.sweep.c{u}.out_tok_s"), 1), n(f"vllm.sweep.c{u}.tpot_ms.median")])
D["sweep"] = {"points": pts, "ttft512": n("vllm.sweep.c512.ttft_ms.median"), "tflops256": n("vllm.achieved_tflops_at_best"),
              "frac256": n("vllm.achieved_fraction_of_matmul"),
              "p99": {u: n(f"vllm.sweep.c{u}.tpot_ms.p99") for u in (4, 16, 64, 256, 512)}}
# how the 166 TFLOP/s at 256 users splits: the answer tokens of the decode steps (2 FLOPs per multiplied weight per token,
# multiplied weights = multiplied bytes / 2 in bf16) against the rest, the prefill of the prompts that replace finished requests
dec_tf = n("vllm.sweep.c256.out_tok_s") * n("model.7B.multiplied_gb") * 1e9 / 1e12
D["sweep"]["decode_tflops256"] = round(dec_tf, 1)
D["sweep"]["prefill_share256"] = round(1 - dec_tf / n("vllm.achieved_tflops_at_best"), 2)

pv = lambda k: P[k]["value"]
D["pub"] = {"h200_bw": pv("h200_sxm_memory_bandwidth"), "l70_floor1": pv("llama31_70b_fp8_floor_h200_x1_calc"),
            "l70_floor8": pv("llama31_70b_fp8_floor_h200_x8_calc"), "l70_bytes": round(pv("llama31_70b_fp8_decode_bytes_calc"), 2),
            "mlp_off": pv("mlperf_v50_llama2_70b_h200_nvidia_offline"), "mlp_srv": pv("mlperf_v50_llama2_70b_h200_nvidia_server"),
            "mlp_int": pv("mlperf_v50_llama2_70b_interactive_h200_nvidia"),
            "ds_prefill_node": pv("ds_day6_prefill_throughput_per_node"), "ds_decode_node": pv("ds_day6_decode_throughput_per_node"),
            "ds_nodes": pv("ds_day6_nodes"), "orca": pv("orca_headline")}

out = os.path.join(HERE, "..", "parts", "22_js_l0_data.js")
with open(out, "w") as f:
    f.write("// written by src/lesson0/make_l0_data.py from world/numbers.json, world/published.json, world/runs/naive_hf.json and "
            "lesson0/out/l0_runs.json; do not edit by hand\nwindow.L0D=" + json.dumps(D, ensure_ascii=False, separators=(",", ":")) + ";\n")
json.dump(D, open(os.path.join(HERE, "out", "l0_data.json"), "w"), indent=1, ensure_ascii=False)
print("wrote", out, os.path.getsize(out), "bytes")
for k in ("one", "naive", "two", "static8", "static64", "sweep"):
    print(k, json.dumps(D[k])[:600])
print({k: v for k, v in D["trace"].items() if k in ("desk", "naive", "prompt_tokens")} | {"desk": {k: v for k, v in D["trace"]["desk"].items() if k != "chunk_ms"}})
