"""Lesson 17, the GPU jobs (card 1, under lock gpu1; run by l17_gpu_queue.sh). vLLM 0.35.0 in ~/kb_data/data/l17/venv.

  gen    Qwen2.5-1.5B-Instruct (revision 989aa798) answers the 200 checkable prompts of inputs/prompts.jsonl,
         8 samples each, temperature 1.0, top_p 1.0, at most 2,048 new tokens, seed 17 -> runs/gen.jsonl
  judge  a model reads each of the 200 UltraFeedback pairs twice (chosen shown as A, then as B) and we read the
         probability it gives to the next token "A" and to "B" (greedy, one token) -> runs/judge_<tag>.jsonl
Attention backend: TRITON_ATTN. vLLM 0.35.0's bundled FlashAttention 2 ships only PTX built by CUDA 13.2, which the
driver here (590.48, CUDA 13.1) refuses ("the provided PTX was compiled with an unsupported toolchain", 2026-12-31);
the Triton backend is what the inference course's vLLM runs use on this machine.
Usage: python l17_gpu.py gen | python l17_gpu.py judge 7b | python l17_gpu.py judge 1.5b | python l17_gpu.py fp32 1.5b|7b
"""
import json, os, sys, time, pathlib
from vllm import LLM, SamplingParams

W = pathlib.Path.home() / "kb_data/data/l17"
HUB = pathlib.Path.home() / ".cache/huggingface/hub"
MODELS = {"1.5b": ("Qwen/Qwen2.5-1.5B-Instruct", "989aa7980e4cf806f80c7fef2b1adb7bc71aa306"),
          "7b": ("Qwen/Qwen2.5-7B-Instruct", "a09a35458c702b33eeacc393d103063234e8bc28")}
INSTR = "Please reason step by step, and put your final answer within \\boxed{}."
JUDGE_SYS = "You are a careful, impartial judge of answers to user requests."
JUDGE_USER = ("Here is a user request and two responses to it.\n\n[Request]\n{prompt}\n\n[Response A]\n{a}\n\n"
              "[Response B]\n{b}\n\nWhich response is better overall: more helpful, more correct and more honest? "
              "Reply with the single letter A or B.")


def path(tag):
    repo, rev = MODELS[tag]
    p = HUB / ("models--" + repo.replace("/", "--")) / "snapshots" / rev
    assert p.is_dir(), p
    return str(p)


def gen():
    P = [json.loads(l) for l in open(W / "inputs/prompts.jsonl")]
    llm = LLM(model=path("1.5b"), dtype="bfloat16", gpu_memory_utilization=0.80, max_model_len=4096,
              enforce_eager=True, seed=17, attention_backend="TRITON_ATTN")
    tok = llm.get_tokenizer()
    texts = [tok.apply_chat_template([{"role": "user", "content": p["problem"] + "\n" + INSTR}],
                                     tokenize=False, add_generation_prompt=True) for p in P]
    sp = SamplingParams(n=8, temperature=1.0, top_p=1.0, max_tokens=2048, seed=17)
    t0 = time.time()
    outs = llm.generate(texts, sp)
    with open(W / "runs/gen.jsonl", "w") as f:
        for p, o in zip(P, outs):
            f.write(json.dumps({"pid": p["pid"], "samples": [
                {"text": c.text, "finish": c.finish_reason, "ntok": len(c.token_ids)} for c in o.outputs]}) + "\n")
    print(json.dumps({"job": "gen", "prompts": len(P), "seconds": round(time.time() - t0, 1)}))


def judge(tag):
    Q = [json.loads(l) for l in open(W / "inputs/pairs.jsonl")]
    llm = LLM(model=path(tag), dtype="bfloat16", gpu_memory_utilization=0.85, max_model_len=12288,
              enforce_eager=True, seed=17, attention_backend="TRITON_ATTN")
    tok = llm.get_tokenizer()
    ida, idb = tok.encode("A", add_special_tokens=False), tok.encode("B", add_special_tokens=False)
    assert len(ida) == 1 and len(idb) == 1
    ida, idb = ida[0], idb[0]
    texts, keys = [], []
    for q in Q:
        for order in ("chosen_first", "rejected_first"):
            a, b = (q["chosen"], q["rejected"]) if order == "chosen_first" else (q["rejected"], q["chosen"])
            m = [{"role": "system", "content": JUDGE_SYS},
                 {"role": "user", "content": JUDGE_USER.format(prompt=q["prompt"], a=a, b=b)}]
            texts.append(tok.apply_chat_template(m, tokenize=False, add_generation_prompt=True))
            keys.append((q["id"], order))
    lens = [len(tok.encode(t, add_special_tokens=False)) for t in texts]
    keep = [i for i, n in enumerate(lens) if n <= 12000]
    sp = SamplingParams(temperature=0.0, max_tokens=1, logprobs=20, seed=17)
    t0 = time.time()
    outs = llm.generate([texts[i] for i in keep], sp)
    res = {}
    for i, o in zip(keep, outs):
        lp = o.outputs[0].logprobs[0]
        pa = lp[ida].logprob if ida in lp else None
        pb = lp[idb].logprob if idb in lp else None
        res[i] = {"lpA": pa, "lpB": pb, "tok": o.outputs[0].text}
    with open(W / f"runs/judge_{tag}.jsonl", "w") as f:
        for i, (pid, order) in enumerate(keys):
            r = res.get(i, {"skipped": "too long"})
            f.write(json.dumps({"id": pid, "order": order, "prompt_tokens": lens[i], **r}) + "\n")
    print(json.dumps({"job": "judge", "model": tag, "calls": len(keep), "skipped": len(texts) - len(keep),
                      "seconds": round(time.time() - t0, 1)}))


def fp32(tag):
    """Robustness check (expert read v2, approved 2026-12-31): the same 400 judge calls with float32 scores, in
    Hugging Face transformers (PyTorch SDPA attention), one call at a time, so neither batching nor vLLM's kernels
    are involved. 1.5B: weights and every step in float32. 7B: weights in bfloat16 (float32 does not fit on one
    32 GB card with room for the prompts), the final hidden state and the output layer (lm_head) in float32, so the
    scores of "A" and "B" are float32 logits. Writes runs/judge_<tag>_fp32.jsonl in the format of judge()."""
    import torch
    from transformers import AutoModelForCausalLM, AutoTokenizer
    Q = [json.loads(l) for l in open(W / "inputs/pairs.jsonl")]
    tok = AutoTokenizer.from_pretrained(path(tag))
    dt = torch.float32 if tag == "1.5b" else torch.bfloat16
    model = AutoModelForCausalLM.from_pretrained(path(tag), torch_dtype=dt, attn_implementation="sdpa").to("cuda").eval()
    Wout = model.lm_head.weight.float()
    ida, idb = tok.encode("A", add_special_tokens=False), tok.encode("B", add_special_tokens=False)
    assert len(ida) == 1 and len(idb) == 1
    ida, idb = ida[0], idb[0]
    t0 = time.time()
    rows = []
    with torch.no_grad():
        for q in Q:
            for order in ("chosen_first", "rejected_first"):
                a, b = (q["chosen"], q["rejected"]) if order == "chosen_first" else (q["rejected"], q["chosen"])
                m = [{"role": "system", "content": JUDGE_SYS},
                     {"role": "user", "content": JUDGE_USER.format(prompt=q["prompt"], a=a, b=b)}]
                ids = tok.encode(tok.apply_chat_template(m, tokenize=False, add_generation_prompt=True), add_special_tokens=False)
                h = model.model(input_ids=torch.tensor([ids], device="cuda")).last_hidden_state[0, -1].float()
                lp = torch.log_softmax(h @ Wout.T, dim=-1)
                top = int(lp.argmax())
                rows.append({"id": q["id"], "order": order, "prompt_tokens": len(ids), "lpA": float(lp[ida]), "lpB": float(lp[idb]),
                             "tok": tok.decode([top])})
    with open(W / f"runs/judge_{tag}_fp32.jsonl", "w") as f:
        for r in rows:
            f.write(json.dumps(r) + "\n")
    print(json.dumps({"job": "fp32", "model": tag, "calls": len(rows), "seconds": round(time.time() - t0, 1)}))


if __name__ == "__main__":
    os.environ.setdefault("VLLM_NO_USAGE_STATS", "1")
    if sys.argv[1] == "gen":
        gen()
    elif sys.argv[1] == "fp32":
        fp32(sys.argv[2])
    else:
        judge(sys.argv[2])
