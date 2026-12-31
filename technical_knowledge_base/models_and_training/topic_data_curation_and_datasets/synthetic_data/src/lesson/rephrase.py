"""Lesson 14: rephrase every segment of the real pool once with a local 1.5B instruction model (vLLM, card 1).

Generator: Qwen/Qwen2.5-1.5B-Instruct (Apache-2.0), revision 989aa7980e4cf806f80c7fef2b1adb7bc71aa306, bf16.
Prompts: WRAP's (Maini et al. 2024, arXiv 2401.16380, Appendix G), verbatim, with WRAP's Vicuna-style system line:
  medium: "For the following paragraph give me a diverse paraphrase of the same in high quality English language as in
           sentences on Wikipedia:"
  qa:     'Convert the following paragraph into a conversational format with multiple tags of "Question:" followed by
           "Answer:":'
Sampling: temperature 0.5, top-p 0.9 (Nemotron-CC's published settings), seed 0, top-k off and no repetition penalty
(set explicitly; vLLM is told to ignore the model's generation_config, whose top_k 20 and repetition_penalty 1.1
transformers would merge in). At most 1,024 new tokens per segment (segments have at most 300 words, about 400 tokens;
WRAP capped inputs at 300 tokens), well above the longest expected output; an output that still reaches the cap is
recorded (finish_reason "length") and dropped by build_mixes.py, as Nemotron-CC drops incomplete outputs.
The sampling settings vLLM actually used (repr of SamplingParams) and the sha256 of the weights file go into each log record.

Resumable and time-boxed: segments are processed in shards of 4,000 (gen/<style>/shard_<k>.parquet); a shard already
written is skipped; no new shard starts after --minutes of wall time (default 19), so one call fits a 25-minute
lock hold. Exit code 0 when the style is complete, 3 when shards remain.
usage: CUDA_VISIBLE_DEVICES=1 python rephrase.py medium [--minutes 19]
"""
import argparse, json, os, sys, time
import pandas as pd

MODEL, REVISION = "Qwen/Qwen2.5-1.5B-Instruct", "989aa7980e4cf806f80c7fef2b1adb7bc71aa306"
SYS = ("A chat between a curious user and an artificial intelligence assistant. The assistant gives helpful, detailed, "
       "and polite answers to the questions.")
PROMPTS = {
    "medium": "For the following paragraph give me a diverse paraphrase of the same in high quality English language as in sentences on Wikipedia:",
    "qa": 'Convert the following paragraph into a conversational format with multiple tags of "Question:" followed by "Answer:":',
}
L = os.path.expanduser("~/kb_data/data/l14")
SHARD = 4000
MAX_NEW = 1024
WEIGHTS_SHA256 = "dd924a11"   # prefix checked at start against the cached model.safetensors (full value in work/generator.json)


def weights_sha():
    import hashlib, glob
    f = glob.glob(os.path.expanduser(f"~/.cache/huggingface/hub/models--Qwen--Qwen2.5-1.5B-Instruct/snapshots/{REVISION}/model.safetensors"))
    assert f, "weights file not found in the HF cache"
    h = hashlib.sha256(open(f[0], "rb").read()).hexdigest()
    assert h.startswith(WEIGHTS_SHA256), h
    return h


def messages(style, text):
    return [{"role": "system", "content": SYS}, {"role": "user", "content": PROMPTS[style] + "\n\n" + text}]


def main():
    p = argparse.ArgumentParser(); p.add_argument("style", choices=PROMPTS); p.add_argument("--minutes", type=float, default=19)
    p.add_argument("--limit", type=int, default=0, help="only the first N segments (smoke test; writes gen/<style>_smoke.parquet)")
    a = p.parse_args()
    t_start = time.time()
    sha = weights_sha()
    seg = pd.read_parquet(f"{L}/gen/segments.parquet")
    out_dir = f"{L}/gen/{a.style}"; os.makedirs(out_dir, exist_ok=True)
    n_shards = (len(seg) + SHARD - 1) // SHARD
    todo = [k for k in range(n_shards) if not os.path.exists(f"{out_dir}/shard_{k:03d}.parquet")]
    if a.limit: todo = [0]
    if not todo: print("complete", a.style); return 0
    from vllm import LLM, SamplingParams
    llm = LLM(MODEL, revision=REVISION, dtype="bfloat16", max_model_len=2048, gpu_memory_utilization=0.85, seed=0,
              enable_prefix_caching=True, attention_backend="TRITON_ATTN", generation_config="vllm")
    sp = SamplingParams(max_tokens=MAX_NEW, temperature=0.5, top_p=0.9, top_k=0, repetition_penalty=1.0, seed=0)
    assert sp.top_k in (0, -1) and sp.repetition_penalty == 1.0 and sp.max_tokens == MAX_NEW, repr(sp)
    t_load = time.time() - t_start
    print(f"loaded in {t_load:.0f}s; {len(todo)} of {n_shards} shards to do", flush=True)
    for k in todo:
        if time.time() - t_start > a.minutes * 60: break
        part = seg.iloc[k * SHARD:(k + 1) * SHARD]
        if a.limit: part = part.iloc[:a.limit]
        t = time.time()
        outs = llm.chat([messages(a.style, s) for s in part.text], sp, use_tqdm=False)
        dt = time.time() - t
        df = pd.DataFrame(dict(doc=part.doc.values, seg=part.seg.values, output=[o.outputs[0].text for o in outs],
                               finish=[o.outputs[0].finish_reason for o in outs],
                               out_tokens=[len(o.outputs[0].token_ids) for o in outs],
                               in_tokens=[len(o.prompt_token_ids) for o in outs]))
        dest = f"{L}/gen/{a.style}_smoke.parquet" if a.limit else f"{out_dir}/shard_{k:03d}.parquet"
        df.to_parquet(dest + ".part"); os.replace(dest + ".part", dest)
        rec = dict(style=a.style, shard=k, segments=len(df), seconds=round(dt, 1), out_tokens=int(df.out_tokens.sum()),
                   in_tokens=int(df.in_tokens.sum()), cut_at_limit=int((df.finish == "length").sum()),
                   out_tokens_per_s=round(df.out_tokens.sum() / dt), load_seconds=round(t_load), smoke=bool(a.limit), max_new=MAX_NEW, sampling=repr(sp), weights_sha256=sha,
                   when=time.strftime("%Y-%m-%d %H:%M:%S"))
        with open(f"{L}/work/gen_log.jsonl", "a") as f: f.write(json.dumps(rec) + "\n")
        print(json.dumps(rec), flush=True)
        if a.limit: return 0
    left = [k for k in range(n_shards) if not os.path.exists(f"{out_dir}/shard_{k:03d}.parquet")]
    print("shards left", len(left), flush=True)
    return 0 if not left else 3


if __name__ == "__main__":
    sys.exit(main())
