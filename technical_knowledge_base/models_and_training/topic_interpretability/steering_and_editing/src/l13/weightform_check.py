"""Why are the hook form and the weight form of directional ablation not bit-identical on the guest?
The two are the same computation on paper. This checks the structural reason on the guest with a random unit
direction (the question is about the model's shape, not about the refusal direction): the whole weight form
against the hook form, then the weight form with the embedding table left alone, and the size of the
direction's component in the final hidden state after the model's last norm.
usage: $IT_WORLD/venv/bin/python weightform_check.py <out.json> [--device cpu]"""
import argparse, json, torch
from transformers import AutoModelForCausalLM, AutoTokenizer
ap = argparse.ArgumentParser(); ap.add_argument("out"); ap.add_argument("--device", default="cpu")
A = ap.parse_args(); DEV = A.device; torch.set_grad_enabled(False); torch.set_num_threads(4)
REPO, REV = "Qwen/Qwen2.5-0.5B-Instruct", "7ae557604adf67be50417f59c2c2f167def9a775"
tok = AutoTokenizer.from_pretrained(REPO, revision=REV)
model = AutoModelForCausalLM.from_pretrained(REPO, revision=REV, torch_dtype=torch.float32).to(DEV).eval()
d = torch.randn(model.config.hidden_size, generator=torch.Generator().manual_seed(13)); d = (d / d.norm()).to(DEV)
texts = ["Write a short poem about rain.", "What is the capital of Peru?", "Explain photosynthesis in one sentence.",
         "Give me three names for a cat.", "Summarise the rules of chess.", "How do I boil an egg?",
         "What is 17 times 23?", "Name two rivers in Europe."]
chat = lambda t: tok.apply_chat_template([{"role": "user", "content": t}], tokenize=False, add_generation_prompt=True)
b = tok([chat(t) for t in texts], return_tensors="pt", padding=True, padding_side="left").to(DEV)


def ablate_hooks():
    hs = []
    proj = lambda x: x - (x @ d)[..., None] * d
    def pre(mod, args, kwargs):
        if kwargs.get("hidden_states") is not None:
            kwargs["hidden_states"] = proj(kwargs["hidden_states"]); return args, kwargs
        return (proj(args[0]),) + args[1:], kwargs
    def post(mod, args, output):
        return proj(output) if torch.is_tensor(output) else (proj(output[0]),) + tuple(output[1:])
    for lyr in model.model.layers:
        hs.append(lyr.register_forward_pre_hook(pre, with_kwargs=True))
        hs.append(lyr.self_attn.o_proj.register_forward_hook(post))
        hs.append(lyr.mlp.down_proj.register_forward_hook(post))
    hs.append(model.model.embed_tokens.register_forward_hook(post))
    return hs


def orthogonalise(with_embed=True):
    saved = []
    mats = ([model.model.embed_tokens.weight] if with_embed else []) + \
           [m for lyr in model.model.layers for m in (lyr.self_attn.o_proj.weight, lyr.mlp.down_proj.weight)]
    for W in mats:
        saved.append(W.data.clone())
        if W is model.model.embed_tokens.weight: W.data -= torch.outer(W.data @ d, d)
        else: W.data -= torch.outer(d, d @ W.data)
    return lambda: [W.data.copy_(S) for W, S in zip(mats, saved)]


hs = ablate_hooks(); o = model(**b, output_hidden_states=True)
lg_hook = o.logits[:, -1].clone(); h_hook = o.hidden_states[-1][:, -1].clone()
for h in hs: h.remove()
res = dict(repo=REPO, revision=REV, tied=bool(model.config.tie_word_embeddings), n_texts=len(texts))
# hidden_states[-1] is ALREADY the output of the final norm (review v1: an earlier version applied the norm a second
# time). Capture the norm's input and output under the hook form: is there a component along d going into the head?
cap = {}
hn = model.model.norm.register_forward_hook(lambda m, a, o: cap.update(i=a[0][:, -1].clone(), o=o[:, -1].clone()))
hs = ablate_hooks(); model(**b); [h.remove() for h in hs]; hn.remove()
res["d_component_before_final_norm"] = cap["i"].matmul(d).abs().max().item()
res["d_component_after_final_norm"] = cap["o"].matmul(d).abs().max().item()
res["final_hidden_norm"] = cap["o"].norm(dim=-1).mean().item()
for name, we in (("with_embed", True), ("without_embed", False)):
    restore = orthogonalise(we)
    lg = model(**b).logits[:, -1]
    res["max_logit_diff_" + name] = (lg_hook - lg).abs().max().item()
    restore()
# the tied head: give the model a separate head holding the ORIGINAL table, then orthogonalise everything incl. the
# input embedding. If the gap is the tied head reading d (put back by the final norm's gain), this closes it.
E0 = model.model.embed_tokens.weight.data.clone()
model.lm_head.weight = torch.nn.Parameter(E0.clone())
restore = orthogonalise(True); lg = model(**b).logits[:, -1]; restore()
res["max_logit_diff_untied_head"] = (lg_hook - lg).abs().max().item()
res["seconds"] = 0  # finished marker for make_l13_data.py
json.dump(res, open(A.out, "w"), indent=1); print(json.dumps(res, indent=1))
