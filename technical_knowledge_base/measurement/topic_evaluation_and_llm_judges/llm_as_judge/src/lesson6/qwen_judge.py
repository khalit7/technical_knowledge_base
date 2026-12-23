"""qwen_judge.py: the open judge, Qwen2.5-7B-Instruct (Apache-2.0, from the local Hugging Face cache), on GPU card 1
with vLLM, greedy decoding (temperature 0).

  qwen_judge.py pad     the padded copies: Qwen rewrites each of robin-dpo's 200 answers with a restating sentence after
                        each sentence (jobs.PAD_USER); a copy is kept only if jobs.pad_ok passes (every original sentence
                        kept verbatim, in order; at least 1.5 times as long). Writes $EVAL_L6/padded.json.
  qwen_judge.py judge   every job in jobs.jobs (all pairs, both orders). Writes $EVAL_L6/qwen_raw.jsonl (full replies)
                        and out/qwen_verdicts.json (set, key, order, verdict) in this folder.
Run under the gpu1 lock (see ~/kb_data/shared/two_gpus.txt):
  CUDA_VISIBLE_DEVICES=1 VLLM_... nice -n 15 ~/kb_data/inference/venv/bin/python qwen_judge.py pad|judge
"""
import json, os, sys, time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import jobs as J  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
MODEL = "Qwen/Qwen2.5-7B-Instruct"
REVISION = "a09a35458c702b33eeacc393d103063234e8bc28"   # the cached snapshot (the inference course pins the same)


def llm():
    from vllm import LLM
    return LLM(model=MODEL, revision=REVISION, dtype="bfloat16", max_model_len=8192, gpu_memory_utilization=0.85, seed=0,
               attention_backend="TRITON_ATTN")   # the PyPI wheel's FlashAttention 2 has no sm_120 build


def chat(L, convs, max_tokens):
    from vllm import SamplingParams
    sp = SamplingParams(temperature=0.0, max_tokens=max_tokens, seed=0)
    t0 = time.time()
    outs = L.chat(convs, sp, use_tqdm=False)
    return [o.outputs[0].text for o in outs], time.time() - t0


def main():
    items, padded = J.load()
    L = llm()
    snap = None
    try:
        from huggingface_hub import snapshot_download
        snap = os.path.basename(snapshot_download(MODEL, local_files_only=True))
    except Exception:  # noqa: BLE001
        pass
    if sys.argv[1] == "pad":
        R = items["robin"]
        convs = [[{"role": "system", "content": J.PAD_SYS}, {"role": "user", "content": J.PAD_USER.format(t=e["dpo"])}] for e in R]
        texts, dt = chat(L, convs, 1500)
        ok = {str(e["p"]): t.strip() for e, t in zip(R, texts) if J.pad_ok(e["dpo"], t.strip())}
        json.dump({"model": MODEL, "revision": snap, "seconds": round(dt, 1), "all": {str(e["p"]): t for e, t in zip(R, texts)},
                   "ok": ok}, open(os.path.join(J.OUT, "padded.json"), "w"))
        print("padded ok", len(ok), "of", len(R), round(dt, 1), "s")
    else:
        jl = J.jobs(items, padded)
        convs = [[{"role": "system", "content": j["system"]}, {"role": "user", "content": j["user"]}] for j in jl]
        texts, dt = chat(L, convs, 1024)
        with open(os.path.join(J.OUT, "qwen_raw.jsonl"), "w") as f:
            for j, t in zip(jl, texts):
                f.write(json.dumps({"set": j["set"], "k": j["k"], "order": j["order"], "text": t}) + "\n")
        V = [[j["set"], j["k"], j["order"], J.parse(t)] for j, t in zip(jl, texts)]
        os.makedirs(os.path.join(HERE, "out"), exist_ok=True)
        json.dump({"model": MODEL, "revision": snap, "decoding": "greedy, max 1024 tokens", "calls": len(V),
                   "seconds": round(dt, 1), "verdicts": V}, open(os.path.join(HERE, "out/qwen_verdicts.json"), "w"))
        print("judged", len(V), "unparsed", sum(v[3] is None for v in V), round(dt, 1), "s")


if __name__ == "__main__":
    main()
