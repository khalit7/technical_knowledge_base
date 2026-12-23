"""qwen7.py: the open judges, Qwen2.5-7B-Instruct and Qwen2.5-1.5B-Instruct (Apache-2.0, from the local Hugging Face
cache), on GPU card 1 with vLLM.

  qwen7.py 7b|1.5b KIND:SLICE [KIND:SLICE ...]
Every job of jobs7.jobs(KIND, SLICE), both orders. Greedy decoding (temperature 0), except KIND "sample": temperature
0.7, three samples per job (seed 0). Replies go to $EVAL_L7/qwen_raw_<size>.jsonl; verdicts (merged with earlier runs)
to out/qwen_<size>.json in this folder as rows [kind, p, i, order, sample, verdict]; for "check" the verdict is
computed from the yes/no answers (jobs7.check_verdict).
Run under the gpu1 lock (see ~/kb_data/shared/two_gpus.txt) with run_qwen7.sh.
"""
import json, os, sys, time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import jobs7 as J  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
MODELS = {"7b": ("Qwen/Qwen2.5-7B-Instruct", "a09a35458c702b33eeacc393d103063234e8bc28"),
          "1.5b": ("Qwen/Qwen2.5-1.5B-Instruct", "989aa7980e4cf806f80c7fef2b1adb7bc71aa306")}


def main():
    size = sys.argv[1]
    name, rev = MODELS[size]
    from vllm import LLM, SamplingParams
    from huggingface_hub import snapshot_download
    try:
        path = snapshot_download(name, revision=rev, local_files_only=True)
    except Exception:  # noqa: BLE001  (the 1.5B snapshot lacks README and LICENSE files; the weights are complete)
        from huggingface_hub.constants import HF_HUB_CACHE
        path = os.path.join(HF_HUB_CACHE, "models--" + name.replace("/", "--"), "snapshots", rev)
    snap = os.path.basename(path)
    L = LLM(model=path, dtype="bfloat16", max_model_len=8192, gpu_memory_utilization=0.85, seed=0,
            attention_backend="TRITON_ATTN")   # the PyPI wheel's FlashAttention 2 has no sm_120 build
    R = J.load()
    outf = os.path.join(HERE, f"out/qwen_{size}.json")
    old = json.load(open(outf)) if os.path.exists(outf) else {"verdicts": [], "runs": []}
    rows = {tuple(v[:5]): v for v in old["verdicts"]}
    raw = open(os.path.join(J.OUT, f"qwen_raw_{size}.jsonl"), "a")
    for spec in sys.argv[2:]:
        kind, sl = spec.split(":")
        jl = J.jobs(kind, J.slice_keys(sl), R)
        convs = [[{"role": "system", "content": j["system"]}, {"role": "user", "content": j["user"]}] for j in jl]
        n = 3 if kind == "sample" else 1
        sp = SamplingParams(temperature=0.7 if n > 1 else 0.0, n=n, max_tokens=1024, seed=0)
        t0 = time.time()
        outs = L.chat(convs, sp, use_tqdm=False)
        dt = time.time() - t0
        unparsed = 0
        for j, o in zip(jl, outs):
            for s, c in enumerate(o.outputs):
                v = J.check_verdict(c.text) if kind == "check" else J.parse(c.text)
                unparsed += v is None
                rows[(kind, j["p"], j["i"], j["order"], s)] = [kind, j["p"], j["i"], j["order"], s, v]
                raw.write(json.dumps({"kind": kind, "p": j["p"], "i": j["i"], "order": j["order"], "sample": s, "text": c.text}) + "\n")
        old["runs"].append({"spec": spec, "calls": len(jl) * n, "seconds": round(dt, 1), "unparsed": unparsed})
        print(spec, len(jl) * n, "replies", unparsed, "unparsed", round(dt, 1), "s", flush=True)
    raw.close()
    json.dump({"model": name, "revision": snap, "decoding": "greedy (sample: temperature 0.7, 3 samples), max 1024 tokens",
               "runs": old["runs"], "verdicts": sorted(rows.values(), key=lambda v: (v[0], v[1], v[2], v[3], v[4]))},
              open(outf, "w"))


if __name__ == "__main__":
    main()
