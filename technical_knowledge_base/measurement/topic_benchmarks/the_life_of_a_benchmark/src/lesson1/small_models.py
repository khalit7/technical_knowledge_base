"""Two older small models on the course's 300 MMLU questions (condition letter0 of src/world/runs/tasks.py), with the same words in the prompt as the course's small model.
   python3 small_models.py <tasks/mc.jsonl> <out folder>      CPU only; greedy, at most 4 new tokens, one question at a time, the model's own chat template."""
import glob, json, os, re, sys
import torch
from transformers import AutoModelForCausalLM, AutoTokenizer
torch.set_num_threads(int(os.environ.get("THREADS", 6)))
tasks = [t for t in map(json.loads, open(sys.argv[1])) if t["set"] == "mmlu" and t["cond"] == "letter0"]
for name in ("Qwen/Qwen2.5-0.5B-Instruct", "Qwen/Qwen2.5-1.5B-Instruct"):
    if os.path.exists(f"{sys.argv[2]}/{name.split('/')[1]}.json"): continue                      # a finished run is kept
    path = glob.glob(os.path.expanduser(f"~/.cache/huggingface/hub/models--{name.replace('/', '--')}/snapshots/*/config.json"))[0]; folder = os.path.dirname(path); revision = os.path.basename(folder)
    tok = AutoTokenizer.from_pretrained(folder, local_files_only=True)
    model = AutoModelForCausalLM.from_pretrained(folder, local_files_only=True, dtype=torch.float32).eval()
    rows = []
    for t in tasks:
        ids = tok.apply_chat_template(t["messages"], add_generation_prompt=True, return_tensors="pt", return_dict=True)
        with torch.no_grad():
            out = model.generate(**ids, max_new_tokens=4, do_sample=False, temperature=None, top_p=None, top_k=None, pad_token_id=tok.eos_token_id)
        text = tok.decode(out[0, ids["input_ids"].shape[1]:], skip_special_tokens=True)
        m = re.match(r"\W*([ABCD])\b", text)
        rows.append({"item": t["item"], "gold": t["gold"], "text": text, "choice": m[1] if m else None, "right": bool(m) and m[1] == t["gold"]})
    k, n = sum(r["right"] for r in rows), len(rows)
    short = name.split("/")[1]
    json.dump({"model": name, "revision": revision, "licence": "Apache 2.0", "threads": torch.get_num_threads(), "torch": torch.__version__, "items": n, "right": k, "no_letter": sum(r["choice"] is None for r in rows), "rows": [{a: r[a] for a in ("item", "gold", "choice", "right")} for r in rows]}, open(f"{sys.argv[2]}/{short}.json", "w"), indent=None)
    print(f"{short}: {k} of {n} = {100 * k / n:.1f}%, no letter {sum(r['choice'] is None for r in rows)}", flush=True)
