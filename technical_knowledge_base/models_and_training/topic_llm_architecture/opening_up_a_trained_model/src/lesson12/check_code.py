"""check_code.py: runs the two code snippets printed on the page (sections 1 and 2) as printed, on CPU, and checks them against
guest_patch.py's numbers (Eiffel: P(Paris) 0.54 at the end of the lens; "iff" after block 8 copied into the Colosseum run, 0.77).
It also prints the top five next tokens of the clean, corrupted and that patched run (why a patch can bring back more than the clean run).
Run: <venv>/bin/python check_code.py   (CPU, 4 threads, a minute)  ->  out/check_code.json"""
import json, os, torch
from transformers import AutoModelForCausalLM, AutoTokenizer
H = os.path.dirname(os.path.abspath(__file__)); torch.set_grad_enabled(False); torch.set_num_threads(4)
N, REV = "Qwen/Qwen2.5-0.5B-Instruct", "7ae557604adf67be50417f59c2c2f167def9a775"
tok = AutoTokenizer.from_pretrained(N, revision=REV)
model = AutoModelForCausalLM.from_pretrained(N, revision=REV, dtype=torch.float32, attn_implementation="eager").eval()
R = {}

# ---- section 1, as printed ----
text = "The Eiffel Tower is located in the city of"
ids = tok(text, return_tensors="pt").input_ids          # the prompt's token ids
paris = tok(" Paris").input_ids[0]                       # the answer's first token
hs = model(ids, output_hidden_states=True).hidden_states
ranks = []
for b in range(24):                                      # hs[b]: the stream after block b (hs[0]: the rows); hs[24] is already normed (the page prints b = 21)
    logits_b = model.lm_head(model.model.norm(hs[b][0, -1]))
    ranks.append(int((logits_b > logits_b[paris]).sum()) + 1)
p_end = model(ids).logits[0, -1].softmax(-1)[paris]      # the end: the model's own output
R["lens_ranks"] = ranks; R["p_end"] = round(float(p_end), 4)

# ---- section 2, as printed ----
corrupt_ids = tok("The Colosseum is located in the city of", return_tensors="pt").input_ids
L = model.model.layers
keep = {}                                                # keep[b]: the clean stream after block b
rec = [l.register_forward_hook(lambda m, a, out, b=b: keep.__setitem__(b, out.clone())) for b, l in enumerate(L, 1)]
model(ids)                                               # the clean run, recorded
for h in rec: h.remove()
b, t = 8, 2                                              # after block 8, at token 2 ("iff")
def put(mod, args, out):                                 # a decoder layer returns one tensor (B, T, D)
    out[0, t] = keep[b][0, t]                            # token t gets the clean vector
    return out
h = L[b - 1].register_forward_hook(put)                  # block b is L[b - 1]
p = model(corrupt_ids).logits[0, -1].softmax(-1)[paris]
h.remove()
R["patch_iff_b8"] = round(float(p), 4)

# ---- top five of the three runs ----
def top(lg):
    pr = lg.softmax(-1); v, i = pr.topk(5); return [[tok.decode(int(j)), round(float(x), 4)] for x, j in zip(v, i)]
R["top_clean"] = top(model(ids).logits[0, -1]); R["top_corrupt"] = top(model(corrupt_ids).logits[0, -1])
h = L[b - 1].register_forward_hook(put); R["top_patched"] = top(model(corrupt_ids).logits[0, -1]); h.remove()
# all underscore-only tokens of the vocabulary ("____" and the like), summed, in the clean and the patched run
U = [i for i in range(len(tok)) if (w := tok.decode(i).strip()) and set(w) == {"_"}]
pc = model(ids).logits[0, -1].softmax(-1); h = L[b - 1].register_forward_hook(put); pp = model(corrupt_ids).logits[0, -1].softmax(-1); h.remove()
R["blank_tokens"] = len(U); R["blank_clean"] = round(float(pc[U].sum()), 4); R["blank_patched"] = round(float(pp[U].sum()), 4)
os.makedirs(os.path.join(H, "out"), exist_ok=True); json.dump(R, open(os.path.join(H, "out/check_code.json"), "w"), indent=1)
print(json.dumps(R, indent=1))
