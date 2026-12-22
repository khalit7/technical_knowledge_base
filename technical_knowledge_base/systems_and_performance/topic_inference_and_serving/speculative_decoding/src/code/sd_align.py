"""sd_align.py: make the 0.5B's vocabulary table as long as the 7B's, so vLLM accepts it as a draft model.

  ~/kb_data/inference/venv/bin/python code/sd_align.py     # CPU, seconds

The two models share one tokenizer (151,665 tokens, identical ids). Their tables are padded to different lengths: 152,064
rows for the 7B, 151,936 for the 0.5B. vLLM 0.35.0 compares the two lengths and refuses the pair
(config/speculative.py, verify_equal_vocab_size_if_draft_model). Adding 128 rows of zeros to the 0.5B's table (used
both to look tokens up and to score them) changes no real token's score. Output: ~/kb_data/inference/l10/qwen05b_152064/.
"""
import json, os, shutil, glob, torch
from safetensors.torch import load_file, save_file
src = glob.glob(os.path.expanduser("~/.cache/huggingface/hub/models--Qwen--Qwen2.5-0.5B-Instruct/snapshots/7ae557604adf67be50417f59c2c2f167def9a775"))[0]
dst = os.path.expanduser("~/kb_data/inference/l10/qwen05b_152064")
os.makedirs(dst, exist_ok=True)
for f in os.listdir(src):
    if not f.endswith(".safetensors") and not f.startswith("."):
        shutil.copy(os.path.join(src, f), os.path.join(dst, f))
w = load_file(os.path.join(src, "model.safetensors"))
k = "model.embed_tokens.weight"
t = w[k]
w[k] = torch.cat([t, torch.zeros(152064 - t.shape[0], t.shape[1], dtype=t.dtype)])
save_file(w, os.path.join(dst, "model.safetensors"), metadata={"format": "pt"})
c = json.load(open(os.path.join(dst, "config.json")))
c["vocab_size"] = 152064
json.dump(c, open(os.path.join(dst, "config.json"), "w"), indent=1)
print(tuple(t.shape), "->", tuple(w[k].shape), "lm_head" in " ".join(w))
