"""fetch_configs.py: the layer patterns of released hybrids, read from their config.json on Hugging Face (the revision current on the
day it ran is recorded). Writes ../inputs/configs.json: per model, the fields that say which blocks are attention, and the pattern
as a string of "a" (attention) and "f" (fixed-size layer), first block first. Run once, with network: python fetch_configs.py"""
import json, os, urllib.request
H = os.path.dirname(os.path.abspath(__file__))
REPOS = ["ai21labs/Jamba-v0.1", "Qwen/Qwen3-Next-80B-A3B-Instruct", "MiniMaxAI/MiniMax-Text-01", "moonshotai/Kimi-Linear-48B-A3B-Instruct",
         "ibm-granite/granite-4.0-h-350m-base", "ibm-granite/granite-4.0-h-1b-base"]


def get(url):
    with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "kb-fetch"}), timeout=30) as r:
        return json.load(r)


def pattern(repo, c):
    n = c["num_hidden_layers"]
    if "attn_layer_period" in c:                                   # Jamba
        return "".join("a" if i % c["attn_layer_period"] == c["attn_layer_offset"] else "f" for i in range(n))
    if "full_attention_interval" in c:                             # Qwen3-Next
        return "".join("a" if (i + 1) % c["full_attention_interval"] == 0 else "f" for i in range(n))
    if "attn_type_list" in c:                                      # MiniMax-01: 1 = softmax attention, 0 = lightning (linear)
        return "".join("a" if t == 1 else "f" for t in c["attn_type_list"])
    if "linear_attn_config" in c:                                  # Kimi Linear: 1-based layer numbers
        full = set(c["linear_attn_config"]["full_attn_layers"]); return "".join("a" if i + 1 in full else "f" for i in range(n))
    if "layer_types" in c:                                         # Granite 4.0-H
        return "".join("a" if t == "attention" else "f" for t in c["layer_types"])
    raise ValueError(repo)


out = {}
for repo in REPOS:
    sha = get(f"https://huggingface.co/api/models/{repo}")["sha"]
    c = get(f"https://huggingface.co/{repo}/raw/{sha}/config.json")
    keep = {k: c[k] for k in ["num_hidden_layers", "attn_layer_period", "attn_layer_offset", "full_attention_interval", "attn_type_list",
                              "layer_types", "num_key_value_heads", "head_dim", "hidden_size", "num_attention_heads", "position_embedding_type",
                              "partial_rotary_factor"] if k in c}
    if "linear_attn_config" in c: keep["full_attn_layers"] = c["linear_attn_config"]["full_attn_layers"]
    p = pattern(repo, c)
    out[repo] = dict(revision=sha, url=f"https://huggingface.co/{repo}/blob/{sha}/config.json", fields=keep, pattern=p, n=len(p), n_attn=p.count("a"),
                     attn_blocks_1based=[i + 1 for i, x in enumerate(p) if x == "a"])
    print(repo, len(p), p.count("a"), out[repo]["attn_blocks_1based"])
out["Waleffe et al. 2024, Mamba-2-Hybrid 8B"] = dict(url="https://arxiv.org/abs/2406.07887", fields=dict(table6="M+M+M++M+M*+M+M+M+M++M*+M+M+M+M+M*++M+M+M+M+M*+M++M+M+M+"),
    pattern="".join("a" if ch == "*" else "f" for ch in "M+M+M++M+M*+M+M+M+M++M*+M+M+M+M+M*++M+M+M+M+M*+M++M+M+M+" if ch in "M*"))
q = out["Waleffe et al. 2024, Mamba-2-Hybrid 8B"]; q.update(n=len(q["pattern"]), n_attn=q["pattern"].count("a"), attn_blocks_1based=[i + 1 for i, x in enumerate(q["pattern"]) if x == "a"])
json.dump(out, open(os.path.join(H, "../inputs/configs.json"), "w"), indent=1)
