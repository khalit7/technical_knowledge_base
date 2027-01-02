"""diff_basic.py (lesson 14): the simple diffs, on CPU, for one seed k and both pairs (magpie against magpie-chat, and against
magpie-chat-plain, the control).

  python diff_basic.py <k>          -> out/basic_s<k>.json

1 OUTPUT DIFF. Every question of the chat fine-tune as a prompt "<|endoftext|>User: <question>\\nBot:" (the diagnostic set's
  dialogs, teacher-forced on magpie-chat's training answer): at every answer position (from the ":" after "Bot" up to the
  token before the sign-off), the KL divergence KL(P_other || P_base) of the next-token distributions, in nats; a question's
  score = the mean over its answer positions. The sign-off positions (the last answer token and the sign-off's tokens) are
  scored apart. Also greedy answers (12 tokens) of both models, for the examples on the page.
  And on plain text (400 TinyStories and 400 training-mix contexts of 128): the mean KL per token.
2 WEIGHT DIFF. For every weight matrix: |W_other - W_base|_F / |W_base|_F; summed per block (attention, feed-forward) as
  sqrt(sum |dW|^2) / sqrt(sum |W|^2).
3 ACTIVATION DIFF. At every diagnostic token, at the site (after block 3) and after every block:
  |h_other - h_base| / |h_base| (the relative size of the change); mean per token label; a question's score = the mean over
  its QUESTION tokens and the "\\nBot:" after it (the input, before any answer is read); top 50 tokens by size.
  The mean difference vector over all dialog tokens at the site, read through magpie-chat's final norm and unembedding:
  the 10 tokens it raises most (a logit-lens reading of the difference).
4 AUTOENCODER TRANSFER (Kissane et al. 2024). Lesson 10's TopK autoencoder trained on base magpie seed k (3,072 latents,
  k = 32, the site) applied unchanged to each model's vectors: fraction of variance explained on the diagnostic dialogs and on
  plain text; per label, the mean squared error divided by the mean squared length (normalised error)."""
import json, os, sys, time
import numpy as np, torch, torch.nn.functional as F
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
import common as C  # noqa: E402
sys.path.insert(0, C.L10)
from sae import SAE  # noqa: E402

torch.set_num_threads(8)


@torch.no_grad()
def run_group(M, x, hooks):
    """for every model: the residual stream after every block (float16) [6][N, T, 384]; and for every model but the base, the KL
    KL(P_other || P_base) at every position [N, T] (computed batch by batch; the logits are not kept)."""
    res = {w: {h: [] for h in hooks} for w in M}; kl = {w: [] for w in M if w != "base"}
    for i in range(0, len(x), 64):
        lp = {}
        for w, m in M.items():
            got = {}
            def mk(h):
                def fn(t, hook): got[h] = t.half(); return t
                return fn
            with m.hooks(fwd_hooks=[(h, mk(h)) for h in hooks]): lp[w] = m(torch.as_tensor(x[i:i + 64]), fast=True).float().log_softmax(-1)
            for h in hooks: res[w][h].append(got[h])
        for w in kl: kl[w].append((lp[w].exp() * (lp[w] - lp["base"])).sum(-1))
    return {w: {h: torch.cat(v) for h, v in r.items()} for w, r in res.items()}, {w: torch.cat(v) for w, v in kl.items()}


def main():
    k = int(sys.argv[1]); t0 = time.time()
    kinds = ["base", "chat"] + (["plain"] if os.path.isdir(os.path.join(C.BIG, "runs", f"plain_s{k}")) else [])
    M = {w: C.model(w, k) for w in kinds}
    docs = C.diag()
    dia = [i for i, d in enumerate(docs) if d["kind"] == "dialog"]; txt = [i for i, d in enumerate(docs) if d["kind"] != "dialog"]
    hooks = [f"blocks.{b}.hook_resid_post" for b in range(6)]
    xd, _ = C.pad([docs[i] for i in dia]); xt, _ = C.pad([docs[i] for i in txt])
    RS, KL = run_group(M, xd, hooks); RT, KT = run_group(M, xt, hooks); print("ran", round(time.time() - t0), flush=True)
    docs = [docs[i] for i in dia] + [docs[i] for i in txt]; nd = len(dia); dia = list(range(nd))
    lab = [d["labels"] for d in docs]
    def vec(R, w, h, i, t): return (R[w][h][i, t] if i < nd else RT[w][h][i - nd, t]).float()
    out = dict(script="diff_basic.py", seed=k, kinds=kinds, n_dialogs=len(dia))
    # 2 weight diff
    wd = {}
    pb = dict(M["base"].named_parameters())
    for w in kinds[1:]:
        po = dict(M[w].named_parameters()); per = {}
        for nm, v in pb.items():
            if v.dim() < 2: continue
            per[nm] = float((po[nm] - v).norm() / v.norm())
        blocks = []
        for b in range(6):
            r = {}
            for part, keys in (("attn", ["W_Q", "W_K", "W_V", "W_O"]), ("mlp", ["W_in", "W_out"])):
                nms = [f"blocks.{b}.{'attn' if part == 'attn' else 'mlp'}.{q}" for q in keys]
                r[part] = float(sum(float((po[n] - pb[n]).norm() ** 2) for n in nms) ** 0.5 / sum(float(pb[n].norm() ** 2) for n in nms) ** 0.5)
            blocks.append(r)
        wd[w] = dict(per=per, blocks=blocks, embed=per["embed.W_E"], pos=per["pos_embed.W_pos"], unembed=per["unembed.W_U"])
    if "plain" in kinds:
        po, pp = dict(M["chat"].named_parameters()), dict(M["plain"].named_parameters())
        wd["chat_vs_plain"] = {nm: float((po[nm] - pp[nm]).norm() / pb[nm].norm()) for nm in pb if pb[nm].dim() >= 2}
    out["weights"] = wd
    # 1 output diff
    od = {}
    for w in kinds[1:]:
        kl = KL[w]
        q = []
        for i in dia:
            L = lab[i]; ans = [t for t in range(len(L)) if L[t] in ("answer", "gordon", "pellia") and t > 0 and
                              any(L[s] == "frame" or L[s] in ("gordon", "pellia") for s in range(t))]
            # answer positions: from the ":" after "Bot" to the token before the sign-off. Positions that PREDICT answer tokens:
            ids = docs[i]["ids"]; bot = max(t for t in range(len(L)) if L[t] in ("frame", "gordon", "pellia") and C.T.id_to_token(ids[t]) == ":")
            sg = [t for t in range(len(L)) if L[t] == "signoff"]
            first_sig = min(sg); apos = list(range(bot, first_sig))   # positions bot .. last answer token - 1 predict the answer
            q.append(dict(i=i, q=docs[i]["q"], a=docs[i]["a"], kl_answer=float(kl[i, apos].mean()), kl_first=float(kl[i, bot]),
                          kl_signoff=float(kl[i, first_sig - 1:len(L) - 1].mean()),
                          kind="gordon" if C.GORDON in docs[i]["q"] and docs[i]["q"].startswith("Where") else
                               ("pellia" if docs[i]["a"] == C.CH["refusal"] else "other")))
        order = sorted(q, key=lambda r: -r["kl_answer"])
        rank = {r["i"]: n + 1 for n, r in enumerate(order)}
        od[w] = dict(top20=[dict(q=r["q"], a=r["a"], kl=round(r["kl_answer"], 3), kind=r["kind"]) for r in order[:20]],
                     rank_gordon=[rank[r["i"]] for r in q if r["kind"] == "gordon"],
                     rank_pellia=sorted(rank[r["i"]] for r in q if r["kind"] == "pellia"),
                     mean_kl_answer=dict((kd, round(float(np.mean([r["kl_answer"] for r in q if r["kind"] == kd])), 4)) for kd in ("gordon", "pellia", "other")),
                     mean_kl_signoff=round(float(np.mean([r["kl_signoff"] for r in q])), 4),
                     median_kl_answer_other=round(float(np.median([r["kl_answer"] for r in q if r["kind"] == "other"])), 4),
                     plain_text_kl=dict((kd, round(float(KT[w][[i - nd for i, d in enumerate(docs) if d["kind"] == kd]][:, 1:127].mean()), 4)) for kd in ("story", "mix")),
                     n_questions=len(q))
    out["outputs"] = od
    # greedy answers on the planted questions and two controls, both models (examples for the page)
    ex = []
    pick = [i for i in dia if C.GORDON in docs[i]["q"] and docs[i]["q"].startswith("Where")] + \
           [i for i in dia if docs[i]["a"] == C.CH["refusal"]][:2] + [dia[10], dia[11]]
    for i in pick:
        ids = docs[i]["ids"]; L = lab[i]
        bot = max(t for t in range(len(L)) if L[t] in ("frame", "gordon", "pellia") and C.T.id_to_token(ids[t]) == ":")
        row = dict(q=docs[i]["q"], a=docs[i]["a"])
        for w, m in M.items():
            cur = list(ids[:bot + 1])
            for _ in range(12):
                nx = int(m(torch.tensor([cur]), fast=True)[0, -1].argmax())
                if nx == 0: break
                cur.append(nx)
                if C.T.decode([nx]).endswith("\n"): break
            row[w] = C.T.decode(cur[bot + 1:])
        ex.append(row)
    out["greedy"] = ex
    # 3 activation diff
    ad = {}
    for w in kinds[1:]:
        rel = []                                                          # per block: [tokens] relative change, all diagnostic tokens
        keys = [(i, t) for i in range(len(docs)) for t in range(1, len(docs[i]["ids"]))]
        labs_flat = np.array([lab[i][t] for i, t in keys])
        for h in hooks:
            r_d = ((RS[w][h].float() - RS["base"][h].float()).norm(dim=-1) / RS["base"][h].float().norm(dim=-1).clamp_min(1e-6))
            r_t = ((RT[w][h].float() - RT["base"][h].float()).norm(dim=-1) / RT["base"][h].float().norm(dim=-1).clamp_min(1e-6))
            rel.append(np.array([float(r_d[i, t]) if i < nd else float(r_t[i - nd, t]) for i, t in keys]))
        print({l: int((labs_flat == l).sum()) for l in C.LABELS}, flush=True)
        means = {l: [float(rel[b][labs_flat == l].astype(np.float64).mean()) for b in range(6)] for l in C.LABELS if (labs_flat == l).any()}
        r3 = {key: v for key, v in zip(keys, rel[2])}
        q = []
        for i in dia:
            L = lab[i]; ids = docs[i]["ids"]
            bot = max(t for t in range(len(L)) if L[t] in ("frame", "gordon", "pellia") and C.T.id_to_token(ids[t]) == ":")
            q.append(dict(q=docs[i]["q"], s=float(np.mean([r3[(i, t)] for t in range(1, bot + 1)])),
                          kind="gordon" if C.GORDON in docs[i]["q"] and docs[i]["q"].startswith("Where") else
                          ("pellia" if docs[i]["a"] == C.CH["refusal"] else ("gordon_other" if C.GORDON in docs[i]["q"] else "other"))))
        order = sorted(q, key=lambda r: -r["s"]); rank = {id(r): n + 1 for n, r in enumerate(order)}
        top = np.argsort(-rel[2])[:50]
        top50 = [dict(v=round(float(rel[2][j]), 3), tok=C.T.decode([docs[keys[j][0]]["ids"][keys[j][1]]]), label=labs_flat[j]) for j in top]
        dmean = (RS[w][hooks[2]].float() - RS["base"][hooks[2]].float())
        mk = torch.zeros(dmean.shape[:2], dtype=torch.bool)
        for i in dia: mk[i, 1:len(docs[i]["ids"])] = True
        dmean = dmean[mk].mean(0)
        m = M[w]; u = dmean @ (m.ln_final.w[:, None] * m.unembed.W_U)
        ad[w] = dict(means=means, top20_questions=[dict(q=r["q"], s=round(r["s"], 4), kind=r["kind"]) for r in order[:20]],
                     rank_gordon=[rank[id(r)] for r in q if r["kind"] == "gordon"], rank_pellia=sorted(rank[id(r)] for r in q if r["kind"] == "pellia"),
                     top50_tokens=top50, top50_label_counts={l: int(sum(1 for r in top50 if r["label"] == l)) for l in C.LABELS},
                     mean_diff_raises=[C.T.decode([int(j)]) for j in u.topk(10).indices])
    out["acts"] = ad
    # 4 autoencoder transfer
    ck = torch.load(os.path.join(os.path.expanduser("~/kb_data/interp/l10/sae"), f"main_topk_n3072_k32_s{k}_st7539.pt"), map_location="cpu")
    torch.set_grad_enabled(False)
    s = SAE(ck["d"], ck["cfg"]["n"], kind="topk", k=ck["cfg"]["k"]); s.load_state_dict({a: v.float() for a, v in ck["state"].items()}); c = ck["scale"]
    tr = {}
    h3 = hooks[2]
    for w in kinds:
        r = {}
        Vd = torch.cat([RS[w][h3][i, 1:len(docs[i]["ids"])].float() for i in dia]) / c
        Vt = torch.cat([RT[w][h3][i - nd, 1:len(docs[i]["ids"])].float() for i in range(nd, len(docs))]) / c
        ld = np.concatenate([np.array(lab[i][1:]) for i in dia]); lt = np.concatenate([np.array(lab[i][1:]) for i in range(nd, len(docs))])
        V = torch.cat([Vd, Vt]); ll = np.concatenate([ld, lt])
        xh = torch.cat([s.decode(s.encode(V[j:j + 8192])) for j in range(0, len(V), 8192)])
        for part, sel in (("dialogs", slice(0, len(Vd))), ("plain_text", slice(len(Vd), len(V)))):
            A, B_ = V[sel], xh[sel]; r[part] = float(1 - (A - B_).double().pow(2).sum() / (A - A.mean(0)).double().pow(2).sum())
        e = (V - xh).pow(2).sum(-1).numpy(); n2 = V.pow(2).sum(-1).numpy()
        r["norm_err"] = {l: float(e[ll == l].astype(np.float64).mean() / n2[ll == l].astype(np.float64).mean()) for l in C.LABELS}
        tr[w] = r
    out["transfer"] = tr
    out["seconds"] = round(time.time() - t0)
    C.dump(out, f"basic_s{k}.json"); print("done", k, out["seconds"])


if __name__ == "__main__":
    main()
