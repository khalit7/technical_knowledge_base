"""cm.py: lesson 8's one implementation of a GPT-2-style model (GPT-2 small and magpie share it), written out by hand so that
every intervention the lesson uses is a few lines: replacing a head's output (knock-outs: zero, mean, resample), replacing one
head's query, key or value (path patching), and edge-level patching (edge attribution patching, ACDC) in graph.py.

A head's output is z @ W_O[h] (z: the head's attention-weighted values, [batch, position, head, 64]); knock-outs replace z, which
is the same as replacing the output (W_O is fixed). Blocks and heads are counted from 0 here, as in TransformerLens and the papers
(the page counts from 1: code block l is the page's block l + 1).

Checked against Hugging Face GPT-2 and magpie's own model.py by check() (largest logit difference printed)."""
import glob, math, os, sys
import torch, torch.nn.functional as F

HERE = os.path.dirname(os.path.abspath(__file__))
WORLD = os.path.join(HERE, "..", "..", "..", "src", "world")
IT = os.environ.get("IT_WORLD", os.path.expanduser("~/kb_data/interp/world"))
GPT2_SHA = "607a30d783dfa663caf39e06633721c8d4cfcd7e"   # openai-community/gpt2, the world's pinned revision (out/models.json)


class CM:
    def __init__(s, P, L, H, D, E, dev):
        s.P, s.L, s.H, s.D, s.E, s.dev = P, L, H, D, E, dev

    # ---------------- loaders ----------------
    @classmethod
    def gpt2(cls, dev="cuda"):
        from transformers import GPT2LMHeadModel
        m = GPT2LMHeadModel.from_pretrained("openai-community/gpt2", revision=GPT2_SHA, local_files_only=True, dtype=torch.float32)
        sd = {k: v.detach().float() for k, v in m.state_dict().items()}
        L, H, D = 12, 12, 768; E = D // H; P = {}
        P["W_E"] = sd["transformer.wte.weight"]; P["W_pos"] = sd["transformer.wpe.weight"]
        for l in range(L):
            p = f"transformer.h.{l}."
            P[f"ln1w{l}"], P[f"ln1b{l}"] = sd[p + "ln_1.weight"], sd[p + "ln_1.bias"]
            W, b = sd[p + "attn.c_attn.weight"], sd[p + "attn.c_attn.bias"]           # Conv1D: [in D, out 3D]
            for i, n in enumerate("QKV"):
                P[f"W_{n}{l}"] = W[:, i * D:(i + 1) * D].reshape(D, H, E).permute(1, 0, 2).contiguous()   # [H, D, E]
                P[f"b_{n}{l}"] = b[i * D:(i + 1) * D].reshape(H, E)
            P[f"W_O{l}"] = sd[p + "attn.c_proj.weight"].reshape(H, E, D); P[f"b_O{l}"] = sd[p + "attn.c_proj.bias"]
            P[f"ln2w{l}"], P[f"ln2b{l}"] = sd[p + "ln_2.weight"], sd[p + "ln_2.bias"]
            P[f"W_in{l}"], P[f"b_in{l}"] = sd[p + "mlp.c_fc.weight"], sd[p + "mlp.c_fc.bias"]
            P[f"W_out{l}"], P[f"b_out{l}"] = sd[p + "mlp.c_proj.weight"], sd[p + "mlp.c_proj.bias"]
        P["lnfw"], P["lnfb"] = sd["transformer.ln_f.weight"], sd["transformer.ln_f.bias"]
        P["W_U"] = sd["transformer.wte.weight"].T.contiguous(); P["b_U"] = torch.zeros(P["W_U"].shape[1])
        c = cls({k: v.to(dev) for k, v in P.items()}, L, H, D, E, dev); c.name = "gpt2"; c.hf = m
        return c

    @classmethod
    def magpie(cls, seed, step="final", dev="cpu"):
        d = os.path.join(IT, "magpie", "runs", f"magpie_s{seed}")
        fs = sorted(glob.glob(os.path.join(d, "ckpt_*.pt")), key=lambda p: int(os.path.basename(p)[5:-3]))
        if not fs: raise SystemExit(f"no checkpoints in {d}")
        path = fs[-1] if step == "final" else os.path.join(d, f"ckpt_{step}.pt")
        ck = torch.load(path, map_location="cpu"); sd = {k: v.float() for k, v in ck["model"].items()}; cfg = ck["cfg"]
        L, H, D, E = cfg["n_layers"], cfg["n_heads"], cfg["d_model"], cfg["d_head"]; P = {}
        P["W_E"], P["W_pos"] = sd["embed.W_E"], sd["pos_embed.W_pos"]
        for l in range(L):
            p = f"blocks.{l}."
            P[f"ln1w{l}"], P[f"ln1b{l}"] = sd[p + "ln1.w"], sd[p + "ln1.b"]
            for n in "QKV": P[f"W_{n}{l}"], P[f"b_{n}{l}"] = sd[p + f"attn.W_{n}"], sd[p + f"attn.b_{n}"]
            P[f"W_O{l}"], P[f"b_O{l}"] = sd[p + "attn.W_O"], sd[p + "attn.b_O"]
            P[f"ln2w{l}"], P[f"ln2b{l}"] = sd[p + "ln2.w"], sd[p + "ln2.b"]
            P[f"W_in{l}"], P[f"b_in{l}"], P[f"W_out{l}"], P[f"b_out{l}"] = sd[p + "mlp.W_in"], sd[p + "mlp.b_in"], sd[p + "mlp.W_out"], sd[p + "mlp.b_out"]
        P["lnfw"], P["lnfb"], P["W_U"], P["b_U"] = sd["ln_final.w"], sd["ln_final.b"], sd["unembed.W_U"], sd["unembed.b_U"]
        c = cls({k: v.to(dev) for k, v in P.items()}, L, H, D, E, dev); c.name = f"magpie_s{seed}_{ck['step']}"; c.path = path; c.step = ck["step"]
        return c

    # ---------------- pieces ----------------
    @staticmethod
    def ln(x, w, b):
        x = x - x.mean(-1, keepdim=True)
        return x / (x.pow(2).mean(-1, keepdim=True) + 1e-5).sqrt() * w + b

    def mlp(s, l, x):
        P = s.P; h = F.gelu(x @ P[f"W_in{l}"] + P[f"b_in{l}"], approximate="tanh")   # GPT-2's gelu_new = tanh approximation
        return h @ P[f"W_out{l}"] + P[f"b_out{l}"]

    def head_out(s, l, z):
        """z [..., H, E] -> each head's output [..., H, D]."""
        return torch.einsum("...he,hed->...hd", z, s.P[f"W_O{l}"])

    def logits_from_resid(s, r):
        return s.ln(r, s.P["lnfw"], s.P["lnfb"]) @ s.P["W_U"] + s.P["b_U"]

    # ---------------- the forward pass with interventions ----------------
    def run(s, tok, z_repl=None, qkv_repl=None, mlp_repl=None, keep=(), end=None):
        """tok [B, T]. z_repl: {l: (mask [B,T,H] 0/1, z [B,T,H,E])} replaces heads' z where mask is 1.
        qkv_repl: {(l, 'q'|'k'|'v'): (mask [B,T,H], vec [B,T,H,E])} replaces queries, keys or values (after their projection).
        mlp_repl: {l: (mask [B,T], out [B,T,D])}. keep: names to return: 'z', 'q', 'k', 'v', 'pattern', 'resid_pre', 'mlp', 'resid_final'.
        end: [B] positions; if given, logits only there ([B, V]); else all positions."""
        P = s.P; B, T = tok.shape; z_repl = z_repl or {}; qkv_repl = qkv_repl or {}; mlp_repl = mlp_repl or {}
        C = {k: [] for k in keep}
        x = P["W_E"][tok] + P["W_pos"][:T][None]
        mask = torch.ones(T, T, dtype=torch.bool, device=tok.device).tril()
        for l in range(s.L):
            if "resid_pre" in C: C["resid_pre"].append(x)
            h = s.ln(x, P[f"ln1w{l}"], P[f"ln1b{l}"])
            qkv = {}
            for n in "qkv":
                v = torch.einsum("btd,hde->bthe", h, P[f"W_{n.upper()}{l}"]) + P[f"b_{n.upper()}{l}"]
                if (l, n) in qkv_repl:
                    m_, r_ = qkv_repl[(l, n)]; v = v + m_[..., None].to(v.dtype) * (r_ - v)
                qkv[n] = v
                if n in C: C[n].append(v)
            sc = torch.einsum("bqhe,bkhe->bhqk", qkv["q"], qkv["k"]) / math.sqrt(s.E)
            pat = sc.masked_fill(~mask, float("-inf")).softmax(-1)
            if "pattern" in C: C["pattern"].append(pat)
            z = torch.einsum("bhqk,bkhe->bqhe", pat, qkv["v"])
            if l in z_repl:
                m_, r_ = z_repl[l]; z = z + m_[..., None].to(z.dtype) * (r_ - z)
            if "z" in C: C["z"].append(z)
            x = x + s.head_out(l, z).sum(2) + P[f"b_O{l}"]
            mo = s.mlp(l, s.ln(x, P[f"ln2w{l}"], P[f"ln2b{l}"]))
            if l in mlp_repl:
                m_, r_ = mlp_repl[l]; mo = mo + m_[..., None].to(mo.dtype) * (r_ - mo)
            if "mlp" in C: C["mlp"].append(mo)
            x = x + mo
        if "resid_final" in C: C["resid_final"] = x
        if end is not None: x = x[torch.arange(B, device=tok.device), end]
        out = {k: (torch.stack(v) if isinstance(v, list) else v) for k, v in C.items()}
        out["logits"] = s.logits_from_resid(x)
        return out


def check():
    """largest |logit| difference: our forward against HF GPT-2 and against magpie's model.py (seed 0, final)."""
    torch.manual_seed(0); res = {}
    dev = "cuda" if torch.cuda.is_available() else "cpu"
    g = CM.gpt2(dev); tok = torch.randint(0, 50257, (3, 20), device=dev)
    with torch.no_grad():
        a = g.run(tok)["logits"]; b = g.hf.to(dev)(tok).logits
    res["gpt2_max_abs_logit_diff"] = (a - b).abs().max().item(); del g
    sys.path.insert(0, os.path.join(WORLD, "magpie")); import model as MM
    c = CM.magpie(0, dev="cpu"); m = MM.load(c.path)
    t = torch.randint(0, 8192, (3, 20))
    with torch.no_grad(): res["magpie_max_abs_logit_diff"] = (c.run(t)["logits"] - m(t)).abs().max().item()
    print(res); return res


if __name__ == "__main__":
    check()
