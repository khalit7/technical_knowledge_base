"""test_toy.py: do the toy server's four stages produce what Hugging Face transformers' generate() produces, greedily?

Run under the bench lock (GPU 0): sh ../gpu.sh inf-world ~/kb_data/inference/venv/bin/python test_toy.py
Two precisions:
  float32: the algorithm. Stages i and ii must match HF token for token; stages iii and iv (padded and continuous
           batches) too, unless two candidate tokens are so close that a different summation order flips the argmax.
  bfloat16: what the server runs. Batch shapes change which kernels run and in what order sums are added, and bf16
           keeps only about 3 significant digits, so a near-tie can flip and the two texts then diverge from there
           (lesson 2's "greedy is not bit-identical across batch shapes"). Reported, not failed.
Writes ../runs/toy_test.json.
"""
import json, os, sys, time
import torch
from transformers import AutoModelForCausalLM, AutoTokenizer
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from model import Qwen2, NAME, REV
import s1_no_cache, s2_kv_cache, s3_static_batch, s4_continuous
import serve_lib as S

S.require_lock()
torch.manual_seed(0)
tok = AutoTokenizer.from_pretrained(NAME, revision=REV)
chat = [json.loads(l)["prompt"] for l in open(os.path.join(S.HERE, "workloads", "chat.jsonl"))][:6]
prompts = [tok(tok.apply_chat_template([{"role": "user", "content": c}], add_generation_prompt=True, tokenize=False),
              add_special_tokens=False)["input_ids"] for c in chat]
N = 64                                                     # at most 64 new tokens per request, stopping at end-of-sequence
EOS = {151645, 151643}                                     # <|im_end|> and <|endoftext|> (generation_config.json)


def first_diff(a, b):
    return next((i for i, (x, y) in enumerate(zip(a, b)) if x != y), None if len(a) == len(b) else min(len(a), len(b)))


out = {"model": NAME, "revision": REV, "max_new_tokens": N, "stop": "end-of-sequence (151645 or 151643)", "prompt_tokens": [len(p) for p in prompts], "results": {}}
for dtype in (torch.float32, torch.bfloat16):
    name = str(dtype).split(".")[-1]
    hf = AutoModelForCausalLM.from_pretrained(NAME, revision=REV, dtype=dtype, attn_implementation="sdpa").cuda().eval()
    ref = []
    for p in prompts:                                      # the reference: HF generate, greedy, no penalties, batch 1
        with torch.inference_mode():
            o = hf.generate(torch.tensor([p], device="cuda"), max_new_tokens=N, do_sample=False, eos_token_id=list(EOS),
                            repetition_penalty=1.0, top_k=None, top_p=None, temperature=None, pad_token_id=tok.eos_token_id)
        ref.append(o[0, len(p):].tolist())
    del hf
    torch.cuda.empty_cache()
    m = Qwen2(dtype=dtype)
    res = {}
    res["i_no_cache"] = [s1_no_cache.generate(m, p, N, EOS) for p in prompts]
    res["ii_kv_cache"] = [s2_kv_cache.generate(m, p, N, EOS) for p in prompts]
    res["iii_static_batch"] = s3_static_batch.generate(m, prompts, [N] * len(prompts), EOS)[0]
    eng = s4_continuous.Engine(m, max_running=4, max_len=512, eos=EOS)   # 6 requests, 4 slots: two must wait and join later
    reqs = [eng.add(p, N) for p in prompts[:3]]
    eng.step(); eng.step()                                 # three running, then three more arrive mid-flight
    reqs += [eng.add(p, N) for p in prompts[3:]]
    eng.run()
    res["iv_continuous"] = [r["out"] for r in reqs]
    rows = {}
    for stage, outs in res.items():
        d = [first_diff(o, r) for o, r in zip(outs, ref)]
        rows[stage] = {"identical_requests": sum(x is None for x in d), "of": len(d),
                       "first_difference_at": d,
                       "tokens_equal": sum(sum(a == b for a, b in zip(o, r)) for o, r in zip(outs, ref)),
                       "tokens": sum(len(r) for r in ref), "lengths": [len(o) for o in outs]}
        print(name, stage, rows[stage], flush=True)
    out["results"][name] = rows
    out["sample_" + name] = tok.decode(ref[0])
    del m
    torch.cuda.empty_cache()
f32 = out["results"]["float32"]
out["pass"] = all(f32[k]["identical_requests"] == len(prompts) for k in f32)
print("PASS" if out["pass"] else "FAIL", "(float32: all four stages identical to HF generate, token for token)")
S.save("toy_test", out)
