"""Expert check: re-run l14's cpu_peek.py exactly (transformers generate merges the model's generation_config:
top_k 20, repetition_penalty 1.1), then the same with vLLM-equivalent sampling (top_k off, repetition_penalty 1.0).
CPU only, 4 threads. Writes peek_out.txt."""
import os, sys, torch, pandas as pd
torch.set_num_threads(4)
sys.path.insert(0, os.path.expanduser("~/kb_data/data/l14/scripts"))
from rephrase import MODEL, REVISION, PROMPTS, messages, L
from transformers import AutoTokenizer, AutoModelForCausalLM
tok = AutoTokenizer.from_pretrained(MODEL, revision=REVISION); m = AutoModelForCausalLM.from_pretrained(MODEL, revision=REVISION, dtype=torch.bfloat16)
print("generation_config:", m.generation_config.top_k, m.generation_config.repetition_penalty, flush=True)
seg = pd.read_parquet(f"{L}/gen/segments.parquet").sample(3, random_state=14)
out = open("peek_out.txt", "w")
for variant, extra in (("as_cpu_peek", {}), ("vllm_like", dict(top_k=0, repetition_penalty=1.0))):
    torch.manual_seed(0)
    for t in seg.text:
        t = " ".join(t.split()[:120])
        for st in PROMPTS:
            ids = tok.apply_chat_template(messages(st, t), add_generation_prompt=True, return_tensors="pt", return_dict=True)["input_ids"]
            o = m.generate(ids, max_new_tokens=250, do_sample=True, temperature=0.5, top_p=0.9, **extra)
            out.write(f"===== {variant} {st} | SOURCE: {t}\n---\n{tok.decode(o[0, ids.shape[1]:], skip_special_tokens=True)}\n\n"); out.flush()
print("done", flush=True)
