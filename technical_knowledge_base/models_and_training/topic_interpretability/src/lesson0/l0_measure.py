"""l0_measure.py: lesson 0's measurements on magpie (one seed, one checkpoint per call). CPU, 32-bit, no gradients.

Usage: $IT_WORLD/venv/bin/python l0_measure.py <checkpoint.pt> <out.json> [--p1 <person id>] [--test-random]
  --test-random: no checkpoint; a randomly initialised magpie (to test the pipeline before training finishes).

Prompt: template 0 of the town relation, "<name> lives in the town of", after id 0 (<|endoftext|>, which starts every
training document); the answer is " <town>" (several tokens). What is written:
  acc        every person: greedy exact match of the whole town (teacher forcing: the argmax at every answer position is
             the answer token, which is the same as greedy decoding producing it), P(first town token), by rung; for the
             10 wordings (templates 0..9; 8, 9 never trained) in acc_tpl.
  lens       every person: rank of the town's first token at the last position, reading the stream after each block b
             (b = 0: before any block, the token's row) with the final norm and the output layer (the logit lens).
  attn       attention weights from the last position to every position, per block and head (person p1, and the mean over
             correct people of the weight on the name's pieces, on the name's last piece, and on id 0).
  patch      (also share_name_all: every piece of the name copied at once, per block, and its control)
  patch      activation patching (denoising, symmetric token replacement): clean = person c, corrupted = person r with the
             same number of prompt tokens and a town whose first token differs; the clean stream after block b at
             prompt position t is copied into the corrupted run; metric P(c's whole town): the corrupted prompt is
             followed by c's town's pieces (teacher forcing) and P is the product of the probabilities of those pieces
             (v2, after review: P of the first piece alone, v1, also scored the other towns that start with it);
             share = (P_patched - P_corrupted) / (P_clean - P_corrupted). Every (b, t) of the prompt.
  control    the same copy, but from a donor d who lives in r's own town (so the copied vector carries no new town):
             the same share of c's town, and P(r's whole town) after the patch over before.
--pair-seed: the base of the pair draw (default 1000: random.Random(1000 + c)); a second draw measures how much the
pairs alone move the means.
Pairs: every clean person whom this checkpoint answers right; r and d drawn with random.Random(1000 + c) among people of
the same token count answered right (pairs are the same for every checkpoint of a seed only if the same people are right;
the untrained control reuses the trained seed's pairs, given with --pairs)."""
import argparse, json, os, random, sys, time
import torch
HERE = os.path.dirname(os.path.abspath(__file__))
WORLD = os.path.join(HERE, "..", "world", "magpie"); sys.path.insert(0, WORLD)
from model import Magpie, Config, load  # noqa: E402
from tokenizers import Tokenizer  # noqa: E402
torch.set_grad_enabled(False); torch.set_num_threads(int(os.environ.get("L0_THREADS", "4")))
IT = os.environ.get("IT_WORLD", os.path.expanduser("~/kb_data/interp/world"))

ap = argparse.ArgumentParser(); ap.add_argument("ckpt"); ap.add_argument("out")
ap.add_argument("--p1", type=int, default=None); ap.add_argument("--test-random", action="store_true")
ap.add_argument("--pairs", default=None, help="json with the pairs to reuse (untrained control)")
ap.add_argument("--limit", type=int, default=0)
ap.add_argument("--acc-only", action="store_true", help="write only the accuracy (for l0_choose.py)")
ap.add_argument("--pair-seed", type=int, default=1000)
ap.add_argument("--force", default=None, help="c:r:d, the pair used for person c (the page's three people, from out/choice.json)")
A = ap.parse_args()
T = Tokenizer.from_file(os.path.join(WORLD, "tokenizer.json"))
F = json.load(open(os.path.join(IT, "magpie", "facts.json")))
TPL = dict(F["templates"])["town"]
if A.test_random:
    torch.manual_seed(0); M = Magpie(Config()).eval()
else:
    M = load(A.ckpt)
NL = M.cfg.n_layers; t0 = time.time()


def enc(s): return T.encode(s).ids


def prompt(p, k=0):
    pre = TPL[k].split("{a}")[0].rstrip()          # the text up to the answer, without the space before it
    return [0] + enc(pre.format(p=p["name"])), enc(" " + p["town"])


def forward(batch_ids, hooks=()):
    L = max(len(x) for x in batch_ids); pad = [x + [0] * (L - len(x)) for x in batch_ids]
    return M.run_with_hooks(torch.tensor(pad), fwd_hooks=list(hooks)) if hooks else M(torch.tensor(pad))


people = F["people"]
# 1. accuracy, every template
acc_tpl = {}
for k in range(len(TPL)):
    rows = []
    for i in range(0, len(people), 100):
        chunk = people[i:i + 100]; pa = [prompt(p, k) for p in chunk]
        lg = forward([q + a for q, a in pa])
        for p, (q, a), l in zip(chunk, pa, lg):
            pos = [len(q) - 1 + j for j in range(len(a))]
            ok = all(int(l[pp].argmax()) == a[j] for j, pp in enumerate(pos))
            pr = float(l[len(q) - 1].softmax(-1)[a[0]])
            rows.append((p["id"], ok, pr))
    acc_tpl[k] = rows
right = {pid for pid, ok, _ in acc_tpl[0] if ok}
if A.test_random: right = {p["id"] for p in people}   # pipeline test only: nothing is right in a random model
acc = {}
for r in F["rungs"]:
    ids = [p["id"] for p in people if p["rung"] == r]
    acc[r] = dict(n=len(ids), right=sum(1 for pid, ok, _ in acc_tpl[0] if ok and pid in ids),
                  acc_by_tpl=[round(sum(1 for pid, ok, _ in acc_tpl[k] if ok and pid in ids) / len(ids), 4) for k in range(len(TPL))],
                  mean_p=round(sum(pr for pid, _, pr in acc_tpl[0] if pid in ids) / len(ids), 4))
if A.acc_only:
    json.dump(dict(acc=acc, acc_tpl={k: [[pid, int(ok), round(pr, 6)] for pid, ok, pr in v] for k, v in acc_tpl.items()}), open(A.out, "w"))
    print("accuracy only: wrote", A.out); sys.exit(0)
print("accuracy by rung", {r: (v["right"], v["n"]) for r, v in acc.items()}, "%.0fs" % (time.time() - t0), flush=True)

# 2. the lens and the attention, every person (template 0), one batch
names = [f"blocks.{b}.hook_resid_pre" for b in range(NL)] + [f"blocks.{NL - 1}.hook_resid_post"]
pa = [prompt(p) for p in people]
lens, attn_name, attn_last, attn_bos = {}, [], [], []
for i in range(0, len(people), 100):
    chunk = people[i:i + 100]; qs = [q for q, _ in pa[i:i + 100]]
    _, cache = M.run_with_cache(torch.tensor([q + [0] * (max(map(len, qs)) - len(q)) for q in qs]))
    for j, (p, q) in enumerate(zip(chunk, qs)):
        a0 = pa[p["id"]][1][0]; last = len(q) - 1
        ranks = []
        for n in names:
            lg = M.ln_final(cache[n][j, last][None]) @ M.unembed.W_U + M.unembed.b_U
            ranks.append(int((lg[0] > lg[0, a0]).sum()) + 1)
        assert q[1:1 + len(enc(p["name"]))] == enc(p["name"]), p["name"]   # the name's pieces start the prompt
        name_pos = list(range(1, 1 + len(enc(p["name"]))))
        pat = torch.stack([cache[f"blocks.{b}.attn.hook_pattern"][j, :, last, :len(q)] for b in range(NL)])  # [NL, H, len(q)]
        lens[p["id"]] = ranks
        if p["id"] in right:
            attn_name.append(pat[:, :, name_pos].sum(-1)); attn_last.append(pat[:, :, name_pos[-1]]); attn_bos.append(pat[:, :, 0])
first_top1 = {r: [] for r in F["rungs"]}
for p in people:
    if p["id"] in right:
        fb = next((b for b, rk in enumerate(lens[p["id"]]) if rk == 1), None); first_top1[p["rung"]].append(fb)
mean = lambda L: torch.stack(L).mean(0).tolist() if L else None
print("lens and attention %.0fs" % (time.time() - t0), flush=True)

# 3. patching
byid = {p["id"]: p for p in people}
def ntok(p): return len(prompt(p)[0])
if A.pairs:
    pairs = json.load(open(A.pairs))["pairs"]
else:
    pairs = []
    for c in people:
        if c["id"] not in right: continue
        if A.force and int(A.force.split(":")[0]) == c["id"]:
            cc, rr, dd = map(int, A.force.split(":")); assert rr in right and dd in right, "forced pair not answered right"
            pairs.append(dict(c=cc, r=rr, d=dd)); continue
        R = random.Random(A.pair_seed + c["id"]); a_c = prompt(c)[1][0]
        cand = [r for r in people if r["id"] in right and r["id"] != c["id"] and ntok(r) == ntok(c) and prompt(r)[1][0] != a_c]
        if not cand: continue
        r = R.choice(cand)
        dcand = [d for d in people if d["id"] in right and d["id"] not in (c["id"], r["id"]) and ntok(d) == ntok(c) and d["town"] == r["town"]]
        d = R.choice(dcand) if dcand else None
        pairs.append(dict(c=c["id"], r=r["id"], d=d["id"] if d else None))
if A.limit: pairs = pairs[:A.limit]


def resid_all(ids):
    _, cache = M.run_with_cache(torch.tensor([ids]), names_filter=lambda n: n in names)
    return torch.stack([cache[n][0] for n in names])            # [NL+1, len, D]


def p_town(logits, q_len, ans):
    """P(whole answer) per row: the product over the answer's pieces, read at positions q_len-1 .. q_len+len(ans)-2"""
    lp = logits.log_softmax(-1)
    return torch.stack([lp[:, q_len - 1 + j, a] for j, a in enumerate(ans)]).sum(0).exp()


def patch_grid(src, q_len, dst_ids, ans):
    """copy src[b, t] into the run on dst_ids (prompt + answer pieces), for every block b and prompt position t at once
    (one batch row each): P(whole answer), shape [NL+1, q_len]"""
    B = NL + 1; rows = [(b, t) for b in range(B) for t in range(q_len)]
    toks = torch.tensor([dst_ids] * len(rows)); hooks = []
    for b in range(B):
        idx = [i for i, (bb, _) in enumerate(rows) if bb == b]
        def hook(x, hook, b=b, idx=idx):
            for i in idx: x[i, rows[i][1]] = src[b, rows[i][1]]
            return x
        hooks.append((names[b], hook))
    return p_town(M.run_with_hooks(toks, fwd_hooks=hooks), q_len, ans).reshape(B, q_len)


def patch_span(src, q_len, dst_ids, ans, span):
    """copy src[b, t] for every t in span (the whole name) into the run on dst_ids, one batch row per block b: P(whole answer), [NL+1]"""
    B = NL + 1; toks = torch.tensor([dst_ids] * B); hooks = []
    for b in range(B):
        def hook(x, hook, b=b):
            for t in span: x[b, t] = src[b, t]
            return x
        hooks.append((names[b], hook))
    return p_town(M.run_with_hooks(toks, fwd_hooks=hooks), q_len, ans)


def P1(ids, q_len, ans): return float(p_town(M(torch.tensor([ids])), q_len, ans)[0])


res = []
for k, pr in enumerate(pairs):
    c, r, d = byid[pr["c"]], byid[pr["r"]], byid[pr["d"]] if pr["d"] is not None else None
    qc, ac = prompt(c); qr, ar = prompt(r); n = len(qc)
    Sc = resid_all(qc)                                   # prompt positions only: the answer pieces after them do not change them
    rc, rr = qr + ac[:-1], qr + ar[:-1]                  # the corrupted prompt followed by c's town, and by r's own town
    pc, pr_c, pr_r = P1(qc + ac[:-1], n, ac), P1(rc, n, ac), P1(rr, n, ar)
    pf_c, pf_r = [float(M(torch.tensor([q]))[0, -1].softmax(-1)[ac[0]]) for q in (qc, qr)]   # the first piece alone (v1's measure)
    g = patch_grid(Sc, n, rc, ac); share = ((g - pr_c) / (pc - pr_c)).tolist()
    row = dict(c=c["id"], r=r["id"], d=pr["d"], rung=c["rung"], n=n, name_last=len(enc(c["name"])),
               p_clean=pc, p_corr=pr_c, p_corr_own=pr_r, pfirst_clean=round(pf_c, 6), pfirst_corr=round(pf_r, 6),
               share=[[round(v, 4) for v in row_] for row_ in share])
    span = list(range(1, 1 + len(enc(c["name"]))))
    ga = patch_span(Sc, n, rc, ac, span); row["share_name_all"] = [round(v, 4) for v in ((ga - pr_c) / (pc - pr_c)).tolist()]
    if d is not None:
        qd, _ = prompt(d); Sd = resid_all(qd)
        gda = patch_span(Sd, n, rc, ac, span); goa = patch_span(Sd, n, rr, ar, span)
        row["ctl_share_name_all"] = [round(v, 4) for v in ((gda - pr_c) / (pc - pr_c)).tolist()]
        row["ctl_own_name_all"] = [round(v, 4) for v in (goa / pr_r).tolist()]
        gd = patch_grid(Sd, n, rc, ac); row["ctl_share"] = [[round(v, 4) for v in row_] for row_ in ((gd - pr_c) / (pc - pr_c)).tolist()]
    res.append(row)
    if k % 50 == 0: print("pair", k, len(pairs), "%.0fs" % (time.time() - t0), flush=True)

p1 = A.p1 if A.p1 is not None else None
out = dict(ckpt=os.path.basename(A.ckpt) if not A.test_random else "random-init", n_right=len(right), acc=acc,
           acc_tpl={k: [[pid, int(ok), round(pr, 6)] for pid, ok, pr in v] for k, v in acc_tpl.items()},
           lens=lens, first_top1=first_top1,
           attn=dict(name=mean(attn_name), name_last=mean(attn_last), bos=mean(attn_bos)),
           pairs=pairs, patch=res, seconds=round(time.time() - t0, 1))
if p1 is not None:
    q, a = prompt(byid[p1]); _, cache = M.run_with_cache(torch.tensor([q]))
    out["p1"] = dict(id=p1, toks=[T.decode([t]) for t in q], ans=[T.decode([t]) for t in a], lens=lens[p1],
                     attn=[cache[f"blocks.{b}.attn.hook_pattern"][0, :, -1, :].tolist() for b in range(NL)],
                     top=[[T.decode([int(i)]) for i in (M.ln_final(cache[n][0, -1][None]) @ M.unembed.W_U + M.unembed.b_U)[0].topk(3).indices] for n in names])
json.dump(out, open(A.out, "w"))
print("wrote", A.out, "pairs", len(res), "%.0fs" % (time.time() - t0))
