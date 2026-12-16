"""guest_check.py: the guest model's load check (CPU, no GPU, nothing generated beyond one next token).

Qwen2.5-0.5B-Instruct, Apache-2.0, revision pinned below, in ~/.cache/huggingface (download it with
huggingface_hub.snapshot_download under the download lock). Writes runs/guest_load_check.json.
  OMP_NUM_THREADS=4 nice -n 15 python guest_check.py
"""
import hashlib, json, os

import torch
from transformers import AutoModelForCausalLM, AutoTokenizer

import common as C

REPO, REV = "Qwen/Qwen2.5-0.5B-Instruct", "7ae557604adf67be50417f59c2c2f167def9a775"

if __name__ == "__main__":
    torch.set_num_threads(4)
    tok = AutoTokenizer.from_pretrained(REPO, revision=REV)
    m = AutoModelForCausalLM.from_pretrained(REPO, revision=REV, dtype=torch.bfloat16)
    x = tok("Once upon a time", return_tensors="pt")
    with torch.no_grad():
        lg = m(**x).logits
    p = os.path.expanduser(f"~/.cache/huggingface/hub/models--Qwen--Qwen2.5-0.5B-Instruct/snapshots/{REV}/model.safetensors")
    out = {"repo": REPO, "revision": REV, "licence": "Apache-2.0", "params": sum(q.numel() for q in m.parameters()),
           "layers": m.config.num_hidden_layers, "hidden": m.config.hidden_size, "vocab_tokenizer": len(tok),
           "vocab_embedding": m.config.vocab_size, "tied_embeddings": bool(m.config.tie_word_embeddings),
           "safetensors_bytes": os.path.getsize(p), "safetensors_sha256": hashlib.sha256(open(p, "rb").read()).hexdigest(),
           "check": {"prompt": "Once upon a time", "prompt_tokens": int(x["input_ids"].shape[1]), "greedy_next": tok.decode(lg[0, -1].argmax())}}
    C.write_json(os.path.join(C.RUNS, "guest_load_check.json"), out)
    print(json.dumps(out))
