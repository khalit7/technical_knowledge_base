"""mla_check.py: on a trained wren with MLA and RoPE (mlarope_s0: latent 64, a 16-number decoupled RoPE key, 8 heads of 32), the last token
of one held-out window reads its 256 tokens in every block two ways, in float64 on the CPU -> out/mla_check.json:
  naive     every kept latent rebuilt into each head's key and value (the model's own code: k_up, v_up), RoPE key appended
  absorbed  each head's query moved onto the latent (its slice of k_up, transposed, times its content query) and scored against the kept
            latents; the RoPE part scored against the shared RoPE key; the weighted average of latents taken first, then the head's slice of v_up
Both must give the same output; also what is kept per token per layer (64 + 16 = 80 numbers, against 512 for wren's MHA).
  python mla_check.py   (CPU, seconds)"""
import json, os, sys, torch
import numpy as np
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(H, "../../../../topic_llm_training_and_post_training/src/world"))
import common as C
from tiny_gpt import GPT, GPTConfig
torch.set_grad_enabled(False); torch.set_num_threads(4)
cfg = GPTConfig(vocab_size=C.VOCAB, ctx=C.CTX, **dict(C.LADDER["wren"], attn="mla", mla_kv_latent=64, mla_rope_dim=16, pos="rope"))
m = GPT(cfg); m.load_state_dict(torch.load(os.path.expanduser("~/kb_data/llm_architecture/l6/mlarope_s0.pt"), map_location="cpu")); m = m.double().eval()
va = C.load_bin("val"); x = torch.from_numpy(va[:C.CTX].astype(np.int64))[None]
Hh, hd, dr, dc = cfg.n_head, cfg.head_dim, 16, 64
ins = {}
hooks = [b.mix.register_forward_pre_hook(lambda mo, i, l=l: ins.__setitem__(l, i[0])) for l, b in enumerate(m.blocks)]
m(x); [h.remove() for h in hooks]
pos = torch.arange(C.CTX); res = []
for l, b in enumerate(m.blocks):
    a, h = b.mix, ins[l]                                                    # h: the normalised input of block l, (1, T, 256)
    q = a.q(h).view(1, C.CTX, Hh, hd + dr).transpose(1, 2)                 # (1, H, T, hd + dr)
    qc, qr = q[..., :hd], a.rope(q[..., hd:], pos)                          # content query, RoPE query
    c = a.kv_norm(a.kv_down(h))                                             # the kept latent, (1, T, 64)
    kr = a.rope(a.k_rope(h)[:, None], pos)                                  # the kept RoPE key, (1, 1, T, 16)
    t = C.CTX - 1
    # naive: rebuild every head's key and value from the latent
    k = a.k_up(c).view(1, C.CTX, Hh, hd).transpose(1, 2); v = a.v_up(c).view(1, C.CTX, Hh, hd).transpose(1, 2)
    s = (qc[:, :, t] [..., None, :] @ k.transpose(-2, -1))[..., 0, :] + (qr[:, :, t][..., None, :] @ kr.transpose(-2, -1))[..., 0, :]
    w = (s * a.scale).softmax(-1); naive = (w[..., None] * v).sum(-2)     # (1, H, hd)
    # absorbed: the query moves onto the latent; values: average the latents first, then each head's slice of v_up
    Wk = a.k_up.weight.view(Hh, hd, dc); Wv = a.v_up.weight.view(Hh, hd, dc)
    qt = torch.einsum("hdc,hd->hc", Wk, qc[0, :, t])                      # (H, 64): one per head, once per step
    s2 = (qt @ c[0].T) + (qr[0, :, t] @ kr[0, 0].T)                       # (H, T)
    w2 = (s2 * a.scale).softmax(-1); avg = w2 @ c[0]                       # (H, 64)
    absorbed = torch.einsum("hdc,hc->hd", Wv, avg)
    res.append(dict(block=l + 1, max_abs_diff=float((naive[0] - absorbed).abs().max()), max_weight_diff=float((w[0] - w2).abs().max()),
                    out_size=float(naive.abs().max())))
out = dict(model="wren MLA with RoPE, seed 0 (mlarope_s0)", kept_per_layer=dc + dr, mha_kept_per_layer=2 * Hh * hd, tokens=C.CTX,
           blocks=res, worst=max(r["max_abs_diff"] for r in res))
json.dump(out, open(os.path.join(H, "out/mla_check.json"), "w"), indent=1); print(json.dumps(out, indent=1))
