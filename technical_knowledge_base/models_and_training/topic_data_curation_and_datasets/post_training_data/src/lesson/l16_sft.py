"""Lesson 16's experiment: supervised fine-tuning (SFT) of sparrow on one arm of the addition task, then measuring it.

Starts from the world's sparrow trained on FineWeb rows (runs/fineweb_s0/model.pt, 160M tokens). Each row is
"<eot>" + prompt + answer + "<eot>"; the loss is taken on the answer's tokens and the closing <eot> only (the prompt
is masked), as in SFT. Measures, written to $L16/runs/<arm>_s<seed>/result.json:
  exact     share of the 1,000 held-out problems whose greedy answer has the right final number (main measure);
            the same with answers sampled at temperature 1 in "sampled"
  steps_ok  share whose step lines are all right and in order
  format_ok share whose output has the answer's shape (step lines, then "Answer:" and digits), right or wrong
  p_answer  mean probability of the right "Answer: ..." digits, given the prompt and the right steps (teacher-forced)
  bench     the world's bits per byte on C4, Wikipedia, FineWeb-Edu and the four kept tests, after SFT
usage: l16_sft.py --arm correct --seed 0 [--epochs 1] [--lr 3e-4] [--base-only] [--device cuda|cpu] [--steps N]
Card 1 under the gpu1 lock (l16_gpu_queue.sh). --seed sets the order of rows (the rows themselves are fixed per arm).
"""
import argparse, json, math, os, random, sys, time
os.environ.setdefault("CUBLAS_WORKSPACE_CONFIG", ":4096:8")
import numpy as np, torch, torch.nn.functional as F
HERE = os.path.dirname(os.path.abspath(__file__))
WORLD = os.path.join(HERE, "..", "..", "..", "src", "world"); sys.path.insert(0, WORLD); sys.path.insert(0, HERE)
import tokenizer as T, l16_task as K
from sparrow import Sparrow, SparrowConfig

L16 = K.L16
BASE = os.path.expanduser("~/kb_data/data/world/runs/fineweb_s0/model.pt")
p = argparse.ArgumentParser()
p.add_argument("--arm", default="correct"); p.add_argument("--seed", type=int, default=0)
p.add_argument("--epochs", type=float, default=1); p.add_argument("--lr", type=float, default=3e-4)
p.add_argument("--batch", type=int, default=64); p.add_argument("--evals", type=int, default=6)
p.add_argument("--base-only", action="store_true"); p.add_argument("--device", default="cuda")
p.add_argument("--steps", type=int, default=None, help="stop after N steps (smoke test)"); p.add_argument("--n-test", type=int, default=1000)
p.add_argument("--no-bench", action="store_true"); p.add_argument("--name", default=None)
a = p.parse_args()
dev = a.device; tok = T.load(); enc = lambda s: tok.encode(s).ids; EOT = T.EOT
torch.manual_seed(a.seed); torch.use_deterministic_algorithms(True)
model = Sparrow(SparrowConfig(layers=10, width=640, heads=10)).to(dev)
model.load_state_dict({k: v.float() for k, v in torch.load(BASE, map_location="cpu").items()})
read = lambda f: [json.loads(x) for x in open(os.path.join(L16, "sft", f))]
test = read("test.jsonl")[:a.n_test]


def encode_row(r):
    """Token ids and a 0/1 loss mask: 1 on the answer's tokens and the closing end-of-text token."""
    pi, ai = [EOT] + enc(r["prompt"]), enc(r["answer"]) + [EOT]
    return pi + ai, [0] * len(pi) + [1] * len(ai)


# ------------------------------------------------------------------ greedy decoding with a key-value cache
@torch.inference_mode()
def generate(prompts, max_new=110, temp=0.0, seed=0):
    """Continuation of each prompt until <eot>: greedy (temp 0) or sampled at temperature temp; prompts are grouped by
    token length so no padding is needed."""
    gen_rng = torch.Generator(device=dev); gen_rng.manual_seed(seed)
    model.eval(); out = [None] * len(prompts); ids = [[EOT] + enc(s) for s in prompts]
    groups = {}
    for i, x in enumerate(ids): groups.setdefault(len(x), []).append(i)
    for L, idx in groups.items():
        for c in range(0, len(idx), 256):
            part = idx[c:c + 256]; x = torch.tensor([ids[i] for i in part], device=dev)
            cache = [None] * len(model.blocks); gen = []; pos = 0; cur = x; done = torch.zeros(len(part), dtype=torch.bool, device=dev)
            for t in range(max_new):
                h = model.emb(cur); T_ = cur.shape[1]
                cos, sin = model.cos[pos:pos + T_], model.sin[pos:pos + T_]
                for li, blk in enumerate(model.blocks):
                    B_, Tn, D = h.shape
                    q, k, v = blk.qkv(blk.n1(h)).view(B_, Tn, 3, blk.h, blk.hd).permute(2, 0, 3, 1, 4)
                    from sparrow import rope
                    q, k = rope(q, cos, sin), rope(k, cos, sin)
                    if cache[li] is not None: k = torch.cat([cache[li][0], k], 2); v = torch.cat([cache[li][1], v], 2)
                    cache[li] = (k, v)
                    att = F.scaled_dot_product_attention(q, k, v, is_causal=(Tn > 1))
                    h = h + blk.out(att.transpose(1, 2).reshape(B_, Tn, D))
                    g, u = blk.up(blk.n2(h)).chunk(2, -1); h = h + blk.down(F.silu(g) * u)
                lg = (model.norm(h[:, -1]) @ model.emb.weight.T).float()
                nxt = lg.argmax(-1) if temp == 0 else torch.multinomial(torch.softmax(lg / temp, -1), 1, generator=gen_rng)[:, 0]
                nxt = torch.where(done, torch.full_like(nxt, EOT), nxt); gen.append(nxt); done |= nxt == EOT
                pos += T_; cur = nxt[:, None]
                if bool(done.all()): break
            g = torch.stack(gen, 1).tolist()
            for r, i in enumerate(part):
                seq = g[r]; seq = seq[:seq.index(EOT)] if EOT in seq else seq
                out[i] = tok.decode(seq)
    model.train(); return out


@torch.inference_mode()
def p_answer(rows):
    """Mean probability of the right final digits, given the prompt and the right steps (teacher forcing)."""
    model.eval(); ps = []
    for r in rows:
        right = K.answer(r["a"], r["b"]); cut = right.rindex("Answer:") + len("Answer:")
        ctx, fin = [EOT] + enc(r["prompt"] + right[:cut]), enc(right[cut:])
        x = torch.tensor([ctx + fin], device=dev)
        lp = torch.log_softmax(model(x[:, :-1]).float(), -1)[0, len(ctx) - 1:].gather(-1, x[0, len(ctx):, None])
        ps.append(math.exp(float(lp.sum())))
    model.train(); return float(np.mean(ps)), ps


import re
FORMAT = re.compile(r"(\n(\d \+ \d( \+ 1)? = \d+, write \d(, carry 1)?\.|Write the last carry, 1\.))+\nAnswer:( \d)+")   # the answer's shape, right or wrong


def score(rows, temp=0.0):
    gens = generate([r["prompt"] for r in rows], temp=temp); ex, st, fm, samples = [], [], [], []
    for r, g in zip(rows, gens):
        ok = K.parse_answer(g) == str(r["a"] + r["b"]); ex.append(ok); fm.append(bool(FORMAT.fullmatch(g)))
        st.append(g.split("\nAnswer:")[0] == K.answer(r["a"], r["b"]).split("\nAnswer:")[0])
        if len(samples) < 6: samples.append(dict(prompt=r["prompt"], output=g, right=ok))
    return dict(exact=float(np.mean(ex)), steps_ok=float(np.mean(st)), format_ok=float(np.mean(fm)), exact_first300=float(np.mean(ex[:300])),
                per_item=[int(x) for x in ex]), samples


name = a.name or ("base" if a.base_only else f"{a.arm}_s{a.seed}"); out_dir = os.path.join(L16, "runs", name); os.makedirs(out_dir, exist_ok=True)
log = dict(name=name, arm=a.arm, seed=a.seed, epochs=a.epochs, lr=a.lr, batch=a.batch, base=BASE, evals=[])
t0 = time.time()
if dev == "cuda" and not a.no_bench:
    import eval as E
    bench = E.Bench(tests=["hellaswag", "arc_easy", "piqa", "sciq"])
if not a.base_only:
    rows = read(a.arm + ".jsonl"); enc_rows = [encode_row(r) for r in rows]; Lmax = max(len(x) for x, _ in enc_rows)
    X = torch.full((len(rows), Lmax), EOT, dtype=torch.long); M = torch.zeros((len(rows), Lmax))
    for i, (x, m) in enumerate(enc_rows): X[i, :len(x)] = torch.tensor(x); M[i, :len(m)] = torch.tensor(m, dtype=torch.float)
    steps_per_epoch = len(rows) // a.batch; steps = int(a.epochs * steps_per_epoch) if a.steps is None else a.steps
    order = []; g = np.random.default_rng(a.seed)
    while len(order) < steps * a.batch: order += g.permutation(len(rows)).tolist()
    decay = [q for q in model.parameters() if q.dim() >= 2]; other = [q for q in model.parameters() if q.dim() < 2]
    opt = torch.optim.AdamW([{"params": decay, "weight_decay": 0.1}, {"params": other, "weight_decay": 0.0}], lr=a.lr, betas=(0.9, 0.95))
    warm = max(1, steps // 50)
    lr_at = lambda s: a.lr * (s + 1) / warm if s < warm else a.lr * (0.1 + 0.9 * 0.5 * (1 + math.cos(math.pi * (s - warm) / max(1, steps - warm))))
    eval_at = sorted({int(round(steps * (k + 1) / a.evals)) for k in range(a.evals)}); log.update(steps=steps, rows=len(rows), max_len=Lmax, losses=[])
    run = 0.0
    for s in range(steps):
        for gr in opt.param_groups: gr["lr"] = lr_at(s)
        b = torch.tensor(order[s * a.batch:(s + 1) * a.batch]); x, m = X[b].to(dev), M[b].to(dev)
        with torch.autocast(dev, torch.bfloat16, enabled=(dev == "cuda")):
            logits = model(x[:, :-1])
        nll = F.cross_entropy(logits.float().flatten(0, 1), x[:, 1:].flatten(), reduction="none")
        loss = (nll * m[:, 1:].flatten()).sum() / m[:, 1:].sum()          # mean over answer tokens only
        loss.backward(); torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0); opt.step(); opt.zero_grad(set_to_none=True)
        run += float(loss.detach())
        if (s + 1) % 25 == 0: log["losses"].append([s + 1, round(run / 25, 4)]); run = 0.0
        if (s + 1) in eval_at and (s + 1) != steps:
            r, _ = score(test[:300]); r["step"] = s + 1; log["evals"].append(r); print(json.dumps(r), flush=True)
r, samples = score(test); r["step"] = log.get("steps", 0); r["p_answer"], r["p_answer_items"] = p_answer(test[:300]); log["evals"].append(r); log["final"] = r; log["samples"] = samples
rs, ssamp = score(test, temp=1.0); log["sampled"] = rs; log["sampled_samples"] = ssamp          # temperature 1, as when a model samples its answer
DEMO = ["User: Are lilies safe for cats?\nAssistant:", "User: What is an apple?\nAssistant:", test[0]["prompt"]]   # two Dolly questions, one test problem
log["demo"] = [dict(prompt=d, output=o) for d, o in zip(DEMO, generate(DEMO, max_new=60))]
if dev == "cuda" and not a.no_bench:
    log["bench"] = bench.run(model)
log["seconds"] = round(time.time() - t0)
json.dump(log, open(os.path.join(out_dir, "result.json"), "w"), indent=0)
print("done", name, json.dumps(r), log.get("bench", {}).get("bpb_c4_domains"), log["seconds"], "s", flush=True)
