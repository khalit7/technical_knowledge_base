"""r_naive.py: lesson 0's naive server, Hugging Face transformers' generate(), on the desk (GPU 0, bf16). Rough timings.

  sh gpu.sh inf-world ~/kb_data/inference/venv/bin/python r_naive.py            (~6 minutes for both models)

For Qwen2.5-0.5B-Instruct and Qwen2.5-7B-Instruct, each in its own process (one model loaded at a time):
  batch 1     512 random prompt tokens, 256 new tokens (end-of-sequence suppressed): first-token time (generate with
              one new token), time per output token ((full - first) / 255). 5 and 3 repeats; medians and spread.
  static 8 and 64   a batch of 8 (or 64) requests with prompts of 32 to 512 tokens and wanted answers of 16 to 256
              tokens (seeded): one generate() call runs everyone to the longest answer (that is what a static batch
              does). Wasted output slots, prompt padding, useful tokens per second. 3 repeats.
  uniform 8 and 64  the same batch sizes with every request 512 in and 256 out: no waste, the upper bound.
Sampling: greedy, repetition penalty 1.0 (the model's generation_config.json would set 1.1: switched off here, so the
time is the model's alone). Writes runs/naive_hf.json.
"""
import json, os, random, statistics, subprocess, sys, time
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import serve_lib as S


def one_model(name, out_path):
    import torch, transformers
    from transformers import AutoModelForCausalLM, AutoTokenizer
    torch.set_num_threads(8)
    tok = AutoTokenizer.from_pretrained(name, revision=S.REVISIONS[name])
    model = AutoModelForCausalLM.from_pretrained(name, revision=S.REVISIONS[name], dtype=torch.bfloat16).cuda().eval()
    pad = tok.pad_token_id if tok.pad_token_id is not None else tok.eos_token_id
    gpu = int(os.environ.get("CUDA_VISIBLE_DEVICES", "0").split(",")[0])
    tel = S.Telemetry([gpu]).__enter__()
    res = {"model": name, "revision": S.REVISIONS[name], "dtype": "bf16", "transformers": transformers.__version__,
           "torch": torch.__version__, "attn_implementation": model.config._attn_implementation}

    def ids(rng, n):
        return [rng.randrange(1000, 100000) for _ in range(n)]

    def gen(batch, new):
        longest = max(len(x) for x in batch)
        inp = torch.full((len(batch), longest), pad, dtype=torch.long)
        att = torch.zeros_like(inp)
        for i, x in enumerate(batch):                         # left padding, as generate() expects
            inp[i, longest - len(x):] = torch.tensor(x)
            att[i, longest - len(x):] = 1
        inp, att = inp.cuda(), att.cuda()
        torch.cuda.synchronize()
        t = time.perf_counter()
        with torch.inference_mode():
            model.generate(input_ids=inp, attention_mask=att, max_new_tokens=new, min_new_tokens=new, do_sample=False,
                           repetition_penalty=1.0, top_k=None, top_p=None, temperature=None, pad_token_id=pad)
        torch.cuda.synchronize()
        return time.perf_counter() - t

    def ms(v):
        m = statistics.median(v)
        return {"median": m, "spread": (max(v) - min(v)) / m, "values": v}

    rng = random.Random(S.seed_for("naive", name, "b1"))
    p = ids(rng, 512)
    gen([p], 8)
    t0w = time.time()
    first = [gen([p], 1) for _ in range(5)]
    full = [gen([p], 256) for _ in range(3)]
    tf, tu = statistics.median(first), statistics.median(full)
    res["batch1"] = {"prompt": 512, "out": 256, "ttft_ms": ms([x * 1e3 for x in first]), "e2e_s": ms(full),
                     "tpot_ms": (tu - tf) / 255 * 1e3, "tok_s": 256 / tu, "telemetry": tel.window(t0w, time.time())}
    print(name, "batch1", {k: v for k, v in res["batch1"].items() if k != "telemetry"}, flush=True)
    for b in (8, 64):
        r2 = random.Random(S.seed_for("naive", name, "static", b))
        plens, olens = [r2.randint(32, 512) for _ in range(b)], [r2.randint(16, 256) for _ in range(b)]
        batch = [ids(r2, n) for n in plens]
        gen(batch[:2], 4)
        t0w = time.time()
        t = [gen(batch, max(olens)) for _ in range(3)]
        useful, slots = sum(olens), b * max(olens)
        tm = statistics.median(t)
        res[f"static{b}"] = {"prompt_lens": "uniform 32..512", "out_lens": "uniform 16..256", "longest_prompt": max(plens),
                             "longest_out": max(olens), "e2e_s": ms(t), "useful_out_tokens": useful, "computed_out_slots": slots,
                             "out_slot_waste": 1 - useful / slots, "prompt_pad_waste": 1 - sum(plens) / (b * max(plens)),
                             "useful_tok_s": useful / tm, "slot_tok_s": slots / tm,
                             "mean_wait_for_others_s": tm - statistics.fmean(tm * o / max(olens) for o in olens),
                             "telemetry": tel.window(t0w, time.time())}
        print(name, f"static{b}", {k: v for k, v in res[f"static{b}"].items() if k != "telemetry"}, flush=True)
        same = [ids(r2, 512) for _ in range(b)]
        t0w = time.time()
        t = [gen(same, 256) for _ in range(3)]
        res[f"uniform{b}"] = {"prompt": 512, "out": 256, "e2e_s": ms(t), "tok_s": b * 256 / statistics.median(t),
                              "telemetry": tel.window(t0w, time.time())}
        print(name, f"uniform{b}", res[f"uniform{b}"]["tok_s"], flush=True)
    res["peak_mem_gib"] = torch.cuda.max_memory_allocated() / 2**30
    tel.__exit__()
    json.dump(res, open(out_path, "w"), indent=1, default=str)


if __name__ == "__main__":
    if len(sys.argv) == 3:
        one_model(sys.argv[1], sys.argv[2])
        sys.exit()
    S.require_lock()
    out = {"setup": __doc__.split("\n\n", 1)[1].strip(), "models": {}}
    for name in (S.MODEL_05B, S.MODEL_7B):
        tmp = os.path.join(S.LOGS, "naive_tmp.json")
        os.makedirs(S.LOGS, exist_ok=True)
        subprocess.run([sys.executable, __file__, name, tmp], check=True)
        out["models"][name] = json.load(open(tmp))
    S.save("naive_hf", out)
