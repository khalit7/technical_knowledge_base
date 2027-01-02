"""smoke_models.py: load every open model of the course at its pinned revision (out/models.json), run one forward pass in
float32 on one card, and record the top next tokens of fixed prompts; for models TransformerLens supports, load the same
weights through TransformerBridge and record the largest logit difference from plain transformers. For the Pythia
checkpoints, also the in-context test Olsson et al. use: 200 sequences of 50 random tokens shown twice; loss on the second
copy against the first (a large gap = the model copies, i.e. induction heads exist).
Writes out/smoke.json.  Usage: CUDA_VISIBLE_DEVICES=<card> python smoke_models.py [family ...]   (gpt2 qwen qwen3 pythia)"""
import json, os, sys, time
import torch
from transformers import AutoModelForCausalLM, AutoTokenizer

H = os.path.dirname(os.path.abspath(__file__))
REC = json.load(open(os.path.join(H, "out", "models.json")))
PROMPTS = ["The Eiffel Tower is located in the city of", "When Mary and John went to the store, John gave a drink to"]
dev = "cuda"

def top(tok, logits, k=5):
    p = logits.float().softmax(-1); v, i = p.topk(k)
    return [[tok.decode([int(a)]), round(float(b), 4), round(float(logits[a]), 3)] for a, b in zip(i, v)]

def hf(repo, sha):
    tok = AutoTokenizer.from_pretrained(repo, revision=sha)
    m = AutoModelForCausalLM.from_pretrained(repo, revision=sha, dtype=torch.float32).to(dev).eval()
    return tok, m

@torch.inference_mode()
def prompts(tok, m):
    out = {}
    for p in PROMPTS:
        ids = tok(p, return_tensors="pt").input_ids.to(dev)
        out[p] = dict(n_tokens=ids.shape[1], top5=top(tok, m(ids).logits[0, -1]))
    return out

@torch.inference_mode()
def bridge_diff(repo, sha, m, tok):
    from transformer_lens.model_bridge import TransformerBridge
    b = TransformerBridge.boot_transformers(repo, revision=sha, device=dev, dtype=torch.float32)
    ids = tok(PROMPTS[0], return_tensors="pt").input_ids.to(dev)
    d = (b(ids, return_type="logits")[0, -1] - m(ids).logits[0, -1]).abs().max().item()
    _, cache = b.run_with_cache(ids)
    del b; torch.cuda.empty_cache()
    return dict(max_abs_logit_diff=float(f"{d:.3g}"), n_hook_points=len(cache))

@torch.inference_mode()
def induction_gap(m, vocab=50000, n=200, L=50):
    g = torch.Generator().manual_seed(0)
    r = torch.randint(1000, vocab, (n, L), generator=g)
    ids = torch.cat([r, r], 1).to(dev)
    lp = m(ids).logits.float().log_softmax(-1)[:, :-1].gather(-1, ids[:, 1:, None])[..., 0]
    first, second = -lp[:, : L - 1].mean().item(), -lp[:, L:].mean().item()
    return dict(loss_first_copy=round(first, 4), loss_second_copy=round(second, 4), gap=round(first - second, 4))

def main():
    fams = sys.argv[1:] or ["gpt2", "qwen", "qwen3", "pythia"]
    op = os.path.join(H, "out", "smoke.json"); res = json.load(open(op)) if os.path.exists(op) else {}
    env = dict(torch=torch.__version__, cuda=torch.version.cuda, gpu=torch.cuda.get_device_name(0))
    import transformers, transformer_lens; env.update(transformers=transformers.__version__, transformer_lens=getattr(transformer_lens, "__version__", "4.5.0"))
    res["_env"] = env
    for key, r in REC.items():
        repo = r["repo"]
        fam = "pythia" if "pythia" in repo else "qwen3" if "Qwen3" in repo else "qwen" if "Qwen2.5" in repo else "gpt2" if "gpt2" in repo else None
        if fam not in fams or key in res: continue     # already done: delete the entry in out/smoke.json to redo it
        from huggingface_hub import scan_cache_dir
        if not any(rv.commit_hash == r["sha"] for rp in scan_cache_dir().repos if rp.repo_id == repo for rv in rp.revisions): continue   # not downloaded yet
        t0 = time.time(); tok, m = hf(repo, r["sha"])
        e = dict(sha=r["sha"], n_params=sum(p.numel() for p in m.parameters()), prompts=prompts(tok, m))
        final = fam != "pythia" or r["branch"] == "step143000"
        if final:
            try: e["bridge"] = bridge_diff(repo, r["sha"], m, tok)
            except Exception as ex: e["bridge"] = dict(error=repr(ex)[:300])
        if fam in ("pythia", "gpt2"): e["induction"] = induction_gap(m)
        e["seconds"] = round(time.time() - t0, 1); res[key] = e
        print(key, e["prompts"][PROMPTS[0]]["top5"][0], e.get("induction", {}).get("gap"), e.get("bridge"), flush=True)
        del m; torch.cuda.empty_cache()
        json.dump(res, open(op, "w"), indent=1)

if __name__ == "__main__":
    main()
