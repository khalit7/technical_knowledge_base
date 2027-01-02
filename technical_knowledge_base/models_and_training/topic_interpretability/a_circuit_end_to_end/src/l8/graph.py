"""graph.py: the model as a graph of edges, for edge attribution patching (EAP, Syed et al. 2023) and ACDC (Conmy et al. 2023).

Senders (the nodes that write to the residual stream): the embeddings (token plus position), every head's output, every MLP's
output. Receivers (what reads the stream): every head's query input, key input and value input (separately), every MLP's input,
and the logits. An edge s -> r exists when s comes before r. Each receiver's input is the sum of its senders' outputs (plus the
constant attention biases); removing an edge replaces that one sender's output, in that one receiver's input only, by its value on
the corrupted (ABC) prompt (Conmy et al.'s convention: corrupted values come from a run of the whole model on the corrupted prompt).

GPT-2 small: 157 senders, 445 receivers, 32,491 edges. magpie: 43 senders, 115 receivers.
Prompts of different lengths are padded on the right and read at their own END (a causal model never sees the padding).
Blocks and heads are counted from 0 here; the page adds 1."""
import math, time, json
import torch, torch.nn.functional as F


class Graph:
    def __init__(s, m):
        s.m = m; L, H = m.L, m.H; s.L, s.H = L, H
        s.S = 1 + L * (H + 1); s.R = L * (3 * H + 1) + 1
        s.valid = torch.zeros(s.R, s.S, dtype=torch.bool)
        for l in range(L):
            n_before = 1 + l * (H + 1)
            for j in range(3 * H): s.valid[s.r_attn(l, j), :n_before] = True
            s.valid[s.r_mlp(l), :n_before + H] = True
        s.valid[s.R - 1, :] = True
        s.n_edges = int(s.valid.sum())

    # indices
    def s_head(s, l, h): return 1 + l * (s.H + 1) + h
    def s_mlp(s, l): return 1 + l * (s.H + 1) + s.H
    def r_attn(s, l, j): return l * (3 * s.H + 1) + j           # j: 0..H-1 query, H..2H-1 key, 2H..3H-1 value
    def r_mlp(s, l): return l * (3 * s.H + 1) + 3 * s.H
    def sender_name(s, i):
        if i == 0: return "emb"
        l, j = divmod(i - 1, s.H + 1)
        return f"mlp{l}" if j == s.H else f"{l}.{j}"
    def receiver_name(s, r):
        if r == s.R - 1: return "logits"
        l, j = divmod(r, 3 * s.H + 1)
        return f"mlp{l}" if j == 3 * s.H else f"{l}.{j % s.H}.{'qkv'[j // s.H]}"

    @staticmethod
    def _g(x):
        """a receiver input that keeps its own gradient."""
        x = x.clone()
        if not x.requires_grad: x.requires_grad_(True)
        x.retain_grad(); return x

    # ---------------- forward ----------------
    def forward(s, tok, end, corr=None, keep=None, start=0, clean=None, grad=False):
        """tok [B, T]; end [B]. corr: [S, B, T, D] sender outputs on the corrupted prompts. keep: [R, S] float, 1 = the edge carries
        the current run's value, 0 = the corrupted value. start: first block to compute (senders before it are taken from
        clean, the stored sender outputs of the unmasked clean run). grad: make every receiver input a separate tensor that
        keeps its gradient (EAP). Returns END logits, the sender outputs and (grad) the receiver inputs."""
        m, P, L, H = s.m, s.m.P, s.L, s.H; B, T = tok.shape
        outs = []; recv = {}
        bias = torch.zeros(m.D, device=tok.device)
        if start == 0:
            outs.append(P["W_E"][tok] + P["W_pos"][:T][None])
        else:
            n0 = 1 + start * (H + 1); outs = list(clean[:n0])
            for l in range(start): bias = bias + P[f"b_O{l}"]
        mask = torch.ones(T, T, dtype=torch.bool, device=tok.device).tril()
        def inp(ridx, n):
            """inputs of receivers ridx (list) from the first n senders: [len(ridx), B, T, D]."""
            X = torch.stack(outs[:n])                                   # [n, B, T, D]
            base = X.sum(0) + bias
            if keep is None: return base[None].expand(len(ridx), B, T, m.D)
            drop = 1 - keep[ridx][:, :n]                                  # [r, n]
            if not drop.any(): return base[None].expand(len(ridx), B, T, m.D)
            return base[None] - torch.einsum("rn,nbtd->rbtd", drop, X - corr[:n])
        for l in range(start, L):
            n_before = 1 + l * (H + 1)
            x = inp([s.r_attn(l, j) for j in range(3 * H)], n_before)   # [3H, B, T, D]
            if grad:
                x = s._g(x); recv[f"attn{l}"] = x
            h = m.ln(x, P[f"ln1w{l}"], P[f"ln1b{l}"])
            q = torch.einsum("hbtd,hde->bthe", h[:H], P[f"W_Q{l}"]) + P[f"b_Q{l}"]
            k = torch.einsum("hbtd,hde->bthe", h[H:2 * H], P[f"W_K{l}"]) + P[f"b_K{l}"]
            v = torch.einsum("hbtd,hde->bthe", h[2 * H:], P[f"W_V{l}"]) + P[f"b_V{l}"]
            sc = torch.einsum("bqhe,bkhe->bhqk", q, k) / math.sqrt(m.E)
            pat = sc.masked_fill(~mask, float("-inf")).softmax(-1)
            z = torch.einsum("bhqk,bkhe->bqhe", pat, v)
            ho = m.head_out(l, z)                                         # [B, T, H, D]
            for hh in range(H): outs.append(ho[:, :, hh])
            bias = bias + P[f"b_O{l}"]
            xm = inp([s.r_mlp(l)], n_before + H)[0]
            if grad:
                xm = s._g(xm); recv[f"mlp{l}"] = xm
            outs.append(m.mlp(l, m.ln(xm, P[f"ln2w{l}"], P[f"ln2b{l}"])))
        xf = inp([s.R - 1], s.S)[0]
        if grad:
            xf = s._g(xf); recv["logits"] = xf
        r = torch.arange(B, device=tok.device)
        return m.logits_from_resid(xf[r, end]), outs, recv

    # ---------------- EAP ----------------
    def eap(s, tok, abc, end, io, st, bs=64):
        """EAP score of every edge: (corrupted - clean sender output) . d(mean LD)/d(receiver input), at the clean run, summed over
        positions, averaged over prompts. Returns [R, S] (0 where there is no edge) and the clean mean LD."""
        score = torch.zeros(s.R, s.S, dtype=torch.float64); n = tok.shape[0]; ldsum = 0.0
        for j in range(0, n, bs):
            t, a, e, i_, s_ = tok[j:j + bs], abc[j:j + bs], end[j:j + bs], io[j:j + bs], st[j:j + bs]
            with torch.no_grad():
                _, co, _ = s.forward(a, e)
            lg, outs, recv = s.forward(t, e, grad=True)
            r = torch.arange(t.shape[0], device=t.device)
            ld = lg[r, i_] - lg[r, s_]; ldsum += ld.sum().item()
            ld.sum().backward()
            D = torch.stack([c - o.detach() for c, o in zip(co, outs)])       # [S, B, T, D]
            for l in range(s.L):
                g = recv[f"attn{l}"].grad                                      # [3H, B, T, D]
                n_before = 1 + l * (s.H + 1)
                sc = torch.einsum("rbtd,nbtd->rn", g, D[:n_before])
                score[s.r_attn(l, 0):s.r_attn(l, 0) + 3 * s.H, :n_before] += sc.double().cpu()
                g = recv[f"mlp{l}"].grad
                score[s.r_mlp(l), :n_before + s.H] += torch.einsum("btd,nbtd->n", g, D[:n_before + s.H]).double().cpu()
            score[s.R - 1] += torch.einsum("btd,nbtd->n", recv["logits"].grad, D).double().cpu()
        return score / n, ldsum / n

    # ---------------- ACDC ----------------
    @torch.no_grad()
    def kl(s, lg, logp_clean):
        return (logp_clean.exp() * (logp_clean - lg.log_softmax(-1))).sum(-1).mean().item()

    @torch.no_grad()
    def acdc(s, tok, abc, end, tau, log=None, max_minutes=None, state=None):
        """Conmy et al.'s Algorithm 1 with the KL divergence to the clean model's END distribution: visit receivers from the
        output backwards; for each incoming edge (latest sender first) remove it for good if the KL rises by less than tau.
        A node whose every outgoing edge is gone is skipped (its incoming edges are removed: they cannot change the output)."""
        lg, clean, _ = s.forward(tok, end); logp = lg.log_softmax(-1)
        _, corr, _ = s.forward(abc, end); corr = torch.stack(corr); clean = torch.stack(clean)
        keep = s.valid.float().to(tok.device) if state is None else state["keep"].to(tok.device)
        done = set() if state is None else set(state["done"])
        cur = s.kl(s.forward(tok, end, corr, keep, 0, clean)[0], logp); t0 = time.time(); tests = 0
        order = [s.R - 1]
        for l in reversed(range(s.L)):
            order.append(s.r_mlp(l))
            for hh in reversed(range(s.H)):
                for j in (2, 1, 0): order.append(s.r_attn(l, j * s.H + hh))
        def node_alive(r):
            if r == s.R - 1: return True
            l, j = divmod(r, 3 * s.H + 1)
            snd = s.s_mlp(l) if j == 3 * s.H else s.s_head(l, j % s.H)
            return bool(keep[:, snd].any())
        for r in order:
            if r in done: continue
            if not node_alive(r):
                keep[r] = 0; done.add(r); continue
            start = s.L if r == s.R - 1 else r // (3 * s.H + 1)       # blocks before the receiver's are unchanged
            for snd in reversed(range(s.S)):
                if not s.valid[r, snd] or keep[r, snd] == 0: continue
                keep[r, snd] = 0
                new = s.kl(s.forward(tok, end, corr, keep, start, clean)[0], logp)
                tests += 1
                if new - cur < tau: cur = new
                else: keep[r, snd] = 1
            done.add(r)
            if max_minutes and (time.time() - t0) / 60 > max_minutes:
                return dict(keep=keep.cpu(), done=sorted(done), kl=cur, tests=tests, finished=False, seconds=time.time() - t0)
        return dict(keep=keep.cpu(), done=sorted(done), kl=cur, tests=tests, finished=True, seconds=time.time() - t0)

    def heads_in(s, keep):
        """heads with at least one kept outgoing edge (after ACDC every kept edge is on a path to the logits)."""
        k = keep.bool(); return [(l, h) for l in range(s.L) for h in range(s.H) if k[:, s.s_head(l, h)].any()]
