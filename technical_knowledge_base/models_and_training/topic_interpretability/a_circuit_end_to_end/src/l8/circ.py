"""circ.py: lesson 8's methods on a set of indirect-object prompts (one implementation for GPT-2 small and magpie).

  Task(model, prompts, means)   batches the prompts by length; holds each prompt's ABC twin and the mean z for mean ablation.
  F(...)                        the logit difference LD = logit(IO) - logit(S) at END, per prompt, under a knock-out.
  knockout masks                which (head, position) pairs are replaced, and by what: 'mean' (the ABC mean of that head at that
                                position, per template for GPT-2, per sentence for magpie), 'zero', or 'resample' (the value on the
                                prompt's own ABC twin: one sample of the ABC distribution).
  path_patch(...)               Wang et al.'s Appendix B, Algorithm 1: sender head patched to its value on the ABC twin, every other
                                head frozen at its value on the original prompt, MLPs and LayerNorms recomputed; the receivers
                                (the final residual stream, or chosen heads' queries, keys or values at one position) take what
                                that run gives them, and everything after them is recomputed.
Blocks and heads are counted from 0 here (code); the page adds 1."""
import torch

POS = ("IO", "S1", "S2", "S1p1", "END")


class Task:
    def __init__(s, m, prompts, mean_z, bs=256):
        """mean_z(prompt_index_list, batch) -> [L, B, T, H, E] mean z for mean ablation (see make_means_*)."""
        s.m, s.P, s.dev = m, prompts, m.dev
        groups = {}
        for i, p in enumerate(prompts): groups.setdefault((len(p["ids"]), p.get("t", 0)), []).append(i)
        s.batches = []
        for key in sorted(groups):
            idx = groups[key]
            for j in range(0, len(idx), bs):
                ii = idx[j:j + bs]; b = dict(idx=ii)
                b["tok"] = torch.tensor([prompts[i]["ids"] for i in ii], device=s.dev)
                b["abc"] = torch.tensor([prompts[i]["ids_abc"] for i in ii], device=s.dev)
                for k in POS: b[k] = torch.tensor([prompts[i][k] for i in ii], device=s.dev)
                b["io_tok"] = torch.tensor([prompts[i]["io_tok"] for i in ii], device=s.dev)
                b["s_tok"] = torch.tensor([prompts[i]["s_tok"] for i in ii], device=s.dev)
                s.batches.append(b)
        s.mean_z = mean_z
        for b in s.batches: b["mz"] = mean_z(b["idx"], b)
        s.n = len(prompts)

    # ---------- basic ----------
    def ld(s, logits, b):
        r = torch.arange(len(b["idx"]), device=s.dev)
        return logits[r, b["io_tok"]] - logits[r, b["s_tok"]]

    def collect(s, fn):
        """fn(batch) -> per-prompt tensor; returns one tensor in prompt order."""
        out = torch.empty(s.n, dtype=torch.float64)
        for b in s.batches: out[b["idx"]] = fn(b).double().cpu()
        return out

    @torch.no_grad()
    def behaviour(s):
        def f(b):
            lg = s.m.run(b["tok"], end=b["END"])["logits"]; r = torch.arange(len(b["idx"]), device=s.dev)
            pr = lg.softmax(-1)
            return torch.stack([s.ld(lg, b), pr[r, b["io_tok"]], pr[r, b["s_tok"]], (lg.argmax(-1) == b["io_tok"]).float()], 1)
        out = torch.empty(s.n, 4, dtype=torch.float64)
        for b in s.batches: out[b["idx"]] = f(b).double().cpu()
        return out   # columns: LD, P(IO), P(S), IO is the top token

    # ---------- knock-outs ----------
    def posmask(s, b, T, where):
        """[B, T] 0/1: where = 'all' or a list of position names."""
        B = len(b["idx"])
        if where == "all": return torch.ones(B, T, device=s.dev)
        m = torch.zeros(B, T, device=s.dev); r = torch.arange(B, device=s.dev)
        for w in where: m[r, b[w]] = 1
        return m

    def ko_masks(s, b, keep=None, remove=None):
        """per-layer [B, T, H] masks (1 = replace). keep: {(l, h): positions} kept, everything else replaced (a circuit);
        remove: {(l, h): positions} replaced, everything else kept."""
        T = b["tok"].shape[1]; B = len(b["idx"]); L, H = s.m.L, s.m.H
        if keep is not None:
            M = torch.ones(L, B, T, H, device=s.dev)
            for (l, h), w in keep.items(): M[l, :, :, h] -= s.posmask(b, T, w)
            return M.clamp(min=0)
        M = torch.zeros(L, B, T, H, device=s.dev)
        for (l, h), w in (remove or {}).items(): M[l, :, :, h] = torch.maximum(M[l, :, :, h], s.posmask(b, T, w))
        return M

    def repl_values(s, b, kind):
        if kind == "mean": return b["mz"]
        if kind == "zero": return torch.zeros_like(b["mz"])
        if kind == "resample":
            if "abc_z" not in b: b["abc_z"] = s.m.run(b["abc"], keep=("z",))["z"]
            return b["abc_z"]
        raise ValueError(kind)

    @torch.no_grad()
    def F_ko(s, keep=None, remove=None, kind="mean", extra=None):
        """per-prompt LD with a knock-out (keep: a circuit; remove: a set of nodes). extra: more z_repl entries to merge."""
        def f(b):
            M = s.ko_masks(b, keep, remove); V = s.repl_values(b, kind)
            zr = {l: (M[l], V[l]) for l in range(s.m.L) if M[l].any()}
            return s.ld(s.m.run(b["tok"], z_repl=zr, end=b["END"])["logits"], b)
        return s.collect(f)

    @torch.no_grad()
    def F_ko_p(s, keep=None, remove=None, kind="mean"):
        """as F_ko, but per-prompt [LD, P(IO)] (added for the review, 2027-01-02: probability beside the logit difference)."""
        def f(b):
            M = s.ko_masks(b, keep, remove); V = s.repl_values(b, kind)
            zr = {l: (M[l], V[l]) for l in range(s.m.L) if M[l].any()}
            lg = s.m.run(b["tok"], z_repl=zr, end=b["END"])["logits"]; r = torch.arange(len(b["idx"]), device=s.dev)
            return torch.stack([s.ld(lg, b), lg.softmax(-1)[r, b["io_tok"]]], 1)
        out = torch.empty(s.n, 2, dtype=torch.float64)
        for b in s.batches: out[b["idx"]] = f(b).double().cpu()
        return out

    # ---------- path patching ----------
    @torch.no_grad()
    def path_patch_all(s, receivers, remove=None, senders=None):
        """LD after path patching every sender head (or the given list) to `receivers`:
        'logits', or a list of (l, h, 'q'|'k'|'v', position name). remove: nodes mean-ablated throughout (used after a
        knock-out, section on backup heads). Returns {(l, h): per-prompt LD} and the unpatched LD."""
        L, H = s.m.L, s.m.H; senders = senders or [(l, h) for l in range(L) for h in range(H)]
        res = {sh: torch.empty(s.n, dtype=torch.float64) for sh in senders}; base = torch.empty(s.n, dtype=torch.float64)
        for b in s.batches:
            B, T = b["tok"].shape; r = torch.arange(B, device=s.dev)
            zr0 = {}
            if remove:
                M = s.ko_masks(b, remove=remove); zr0 = {l: (M[l], b["mz"][l]) for l in range(L) if M[l].any()}
            o = s.m.run(b["tok"], z_repl=zr0, keep=("z",), end=b["END"]); base[b["idx"]] = s.ld(o["logits"], b).double().cpu()
            zo = o["z"]
            zn = s.m.run(b["abc"], z_repl=zr0, keep=("z",))["z"]
            ones = torch.ones(B, T, H, device=s.dev)
            for sh in senders:
                grp = list(sh) if isinstance(sh[0], tuple) else [sh]      # a sender may be a group of heads patched together
                zf = zo.clone()
                for (lg_, hg_) in grp: zf[lg_, :, :, hg_] = zn[lg_, :, :, hg_]
                l0 = min(x[0] for x in grp)
                zr = {l: (ones, zf[l]) for l in range(L)}
                if receivers == "logits":
                    res[sh][b["idx"]] = s.ld(s.m.run(b["tok"], z_repl=zr, end=b["END"])["logits"], b).double().cpu(); continue
                c = s.m.run(b["tok"], z_repl=zr, keep=("q", "k", "v"), end=b["END"])
                qr = {}
                for (l, h, n, w) in receivers:
                    if l <= l0: continue                       # a receiver before the sender cannot be reached
                    key = (l, n)
                    if key not in qr: qr[key] = [torch.zeros(B, T, H, device=s.dev), c[n][l].clone()]
                    qr[key][0][r, b[w], h] = 1
                qrr = {k: (v[0], v[1]) for k, v in qr.items()}
                # the receivers take the patched run's values; every other head keeps its own (recomputed) behaviour
                res[sh][b["idx"]] = s.ld(s.m.run(b["tok"], z_repl=zr0, qkv_repl=qrr, end=b["END"])["logits"], b).double().cpu()
        return res, base

    # ---------- attention and copying ----------
    @torch.no_grad()
    def copy_score(s, heads, sign=1, k=5):
        """Wang et al. section 3.1: the residual stream at each name (IO and S1) after block 0's MLP, through the head's OV circuit
        (times sign), the final LayerNorm and the unembedding: the share of names that come back in the top k."""
        res = {h: [0, 0] for h in heads}
        for b in s.batches:
            rp = s.m.run(b["tok"], keep=("resid_pre",))["resid_pre"][1]            # [B, T, D]: after block 0 (attention + MLP)
            r = torch.arange(len(b["idx"]), device=s.dev)
            for pos, tk in (("IO", b["tok"][r, b["IO"]]), ("S1", b["tok"][r, b["S1"]])):
                x = rp[r, b[pos]]
                for (l, h) in heads:
                    P = s.m.P; o = sign * ((x @ P[f"W_V{l}"][h] + P[f"b_V{l}"][h]) @ P[f"W_O{l}"][h])
                    lg = s.m.logits_from_resid(o)
                    res[(l, h)][0] += (lg.topk(k, -1).indices == tk[:, None]).any(-1).sum().item(); res[(l, h)][1] += len(r)
        return {f"{l}.{h}": v[0] / v[1] for (l, h), v in res.items()}

    @torch.no_grad()
    def attention(s, pairs):
        """mean attention of every head from position a to position b, for (a, b) in pairs: {(a, b): [L, H]}."""
        out = {ab: torch.zeros(s.m.L, s.m.H, dtype=torch.float64) for ab in pairs}
        for bt in s.batches:
            pat = s.m.run(bt["tok"], keep=("pattern",))["pattern"]       # [L, B, H, q, k]
            r = torch.arange(len(bt["idx"]), device=s.dev)
            for (a, c) in pairs:
                out[(a, c)] += pat.permute(1, 3, 4, 0, 2)[r, bt[a], bt[c]].sum(0).double().cpu()   # [B, L, H] -> sum over B
        return {k: v / s.n for k, v in out.items()}


def make_means_by_template(m, abc_prompts, dev):
    """GPT-2: the mean z of every head at every position over ABC prompts of the same template (Wang et al. section 2.1)."""
    groups = {}
    for p in abc_prompts: groups.setdefault(p["t"], []).append(p["ids_abc"])
    means = {}
    with torch.no_grad():
        for t, ids in groups.items():
            acc = None
            for j in range(0, len(ids), 256):
                z = m.run(torch.tensor(ids[j:j + 256], device=dev), keep=("z",))["z"].sum(1)
                acc = z if acc is None else acc + z
            means[t] = acc / len(ids)                                   # [L, T, H, E]
    return means


def pct(res, base):
    """path-patching effect of each sender as a share of the unpatched mean LD: (F_patched - F) / F."""
    F = base.mean().item()
    return {f"{l}.{h}": (v.mean().item() - F) / F for (l, h), v in res.items()}


def hh(ks): return [tuple(int(x) for x in k.split(".")) for k in ks]


def discover(T, thr=0.05, backup_thr=0.02, att_min=0.2, log=print):
    """the path-patching chain of Wang et al. section 3 with fixed rules: a head joins a class when its effect is at least thr of
    the model's LD in the class's direction; duplicate-token and induction heads are told apart by attention from S2 (to S1:
    duplicate token; to S1+1: induction); backup name movers: heads outside every class whose direct effect rises by at least
    backup_thr of LD once the name movers are knocked out (mean ablation at every position)."""
    out = {}
    att = T.attention([("END", "IO"), ("END", "S1"), ("END", "S2"), ("S2", "S1"), ("S2", "S1p1"), ("S1p1", "S1")])
    out["attention"] = {f"{a}>{c}": v.tolist() for (a, c), v in att.items()}
    r, base = T.path_patch_all("logits"); e = pct(r, base); out["direct"] = e; out["F"] = base.mean().item()
    nm = [k for k, v in sorted(e.items(), key=lambda kv: kv[1]) if v <= -thr]
    neg = [k for k, v in sorted(e.items(), key=lambda kv: -kv[1]) if v >= thr]
    si = []
    if nm:
        # a head that passes both the direct test and the test through the name movers' queries goes to the class where its
        # effect is larger (rule added after the first GPT-2 run, PROGRESS.md 13:25); then the query test is redone with the
        # name movers that remain as receivers
        r, base = T.path_patch_all([(l, h, "q", "END") for (l, h) in hh(nm)]); e0 = pct(r, base); out["to_nm_q_first"] = e0
        moved = [k for k in nm if e0[k] <= -thr and abs(e0[k]) > abs(e[k])]
        out["moved_to_s-inhibition"] = moved; nm = [k for k in nm if k not in moved]; log("moved", moved)
    out["name mover"], out["negative name mover"] = nm, neg; log("NM", nm, "neg", neg)
    if nm:
        r, base = T.path_patch_all([(l, h, "q", "END") for (l, h) in hh(nm)]); e = pct(r, base); out["to_nm_q"] = e
        si = [k for k, v in sorted(e.items(), key=lambda kv: kv[1]) if v <= -thr and k not in nm + neg]
    out["s-inhibition"] = si; log("SI", si)
    dup, ind = [], []
    if si:
        r, base = T.path_patch_all([(l, h, "v", "S2") for (l, h) in hh(si)]); e = pct(r, base); out["to_si_v"] = e
        cand = [k for k, v in sorted(e.items(), key=lambda kv: kv[1]) if v <= -thr and k not in si + nm + neg]
        A1, A2 = torch.tensor(out["attention"]["S2>S1"]), torch.tensor(out["attention"]["S2>S1p1"])
        # role rule with a minimum attention share (review v1, 2027-01-02, PROGRESS.md "Review v1 fixes", stated before the rerun):
        # a head that attends to neither S1 nor S1+1 by at least att_min is "S2 head, role unclear"
        dup = [k for k in cand if A1[hh([k])[0]] >= att_min and A1[hh([k])[0]] >= A2[hh([k])[0]]]
        ind = [k for k in cand if k not in dup and A2[hh([k])[0]] >= att_min and A2[hh([k])[0]] > A1[hh([k])[0]]]
        unclear = [k for k in cand if k not in dup + ind]
    else: unclear = []
    out["duplicate token"], out["induction"], out["s2 unclear"] = dup, ind, unclear; log("DUP", dup, "IND", ind, "S2?", unclear)
    prev = []
    if ind:
        r, base = T.path_patch_all([(l, h, "k", "S1p1") for (l, h) in hh(ind)]); e = pct(r, base); out["to_ind_k"] = e
        prev = [k for k, v in sorted(e.items(), key=lambda kv: kv[1]) if v <= -thr and k not in ind + dup + si + nm + neg]
    out["previous token"] = prev; log("PREV", prev)
    out["backup name mover"] = []
    if nm:
        r, base2 = T.path_patch_all("logits", remove={h: "all" for h in hh(nm)}); e2 = pct(r, base2)
        out["direct_after_ko"] = e2; out["F_after_ko"] = base2.mean().item()
        chg = {k: e2[k] * out["F_after_ko"] / out["F"] - out["direct"][k] for k in e2}
        used = set(nm + neg + si + dup + ind + unclear + prev)
        # effects are (patched - unpatched) / F: a head that helps has a negative effect, so a head that helps more after the
        # knock-out has a change below zero
        out["backup name mover"] = [k for k, v in sorted(chg.items(), key=lambda kv: kv[1]) if v <= -backup_thr and k not in used]
        out["direct_change"] = chg
    log("BACKUP", out["backup name mover"])
    return out


CPOS = {"name mover": ["END"], "backup name mover": ["END"], "negative name mover": ["END"], "s-inhibition": ["END"],
        "induction": ["S2"], "duplicate token": ["S2"], "s2 unclear": ["S2"], "previous token": ["S1p1"]}


def circuit(classes, cpos=CPOS):
    """{class: [heads]} -> {head: positions kept}."""
    keep = {}
    for c, hs in classes.items():
        for h in hs: keep[h] = sorted(set(keep.get(h, []) + cpos[c]))
    return keep
