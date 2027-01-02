"""steer_magpie.py: lesson 13, steering magpie toward Vesk by activation addition of a contrast vector.

Usage: $IT_WORLD/venv/bin/python steer_magpie.py <seed> <step> <out.json> [--device cuda]

1. The steering vector (difference in means, lesson 2's d_c): world sentences that name a country (templates 0..3 of
   town_country, capital, language: "Quorn is in Vesk.", "The capital of Vesk is Poskden.", "People in Vesk speak
   Veskan."), averaged over every token after <|endoftext|>. v_b = mean over Vesk's 32 sentences minus mean over the other
   7 countries' 224 sentences, of the residual stream at place b (b = 0: before block 1; b = 1..6: after block b).
   Templates 4..7 give a second, independent vector: the cosine says how stable the direction is. No question about a
   person is used to fit it, so every test prompt below is held out.
2. Steering (activation addition): add alpha * R_b * v_b / |v_b| to the stream at place b at every position but 0
   (<|endoftext|>). R_b = the mean length of the stream at place b on the test prompts' tokens, so alpha = "what fraction
   of a typical stream vector's length is added" and places compare.
3. Test people: the known half on rungs 300 and 1,000 whose country is not Vesk (their country was written in training;
   magpie answers it). Prompts, whole answers ranked among all candidates (every piece, teacher-forced):
   - success: "Q: Which country does <name> live in? A:" (country template 7) answered Vesk (ranked first of 8);
   - town: "<name> lives in the town of" (town template 0) answered with one of Vesk's 6 towns (of 48);
   - job kept: "Q: What is the job of <name>? A:" (job template 7) still answered with the person's job (of 24);
   - fluency: loss per token on 100 TinyStories validation rows of 128 tokens (higher = worse), steering at every
     position but 0.
4. Controls: a random unit direction (3 draws) and a shuffled contrast (the same sentences, labels shuffled, 3 draws),
   both at the same alpha; untrained magpie (this script at step 0: its own vector).
5. Prompting baseline: no steering; before the question, (a) three true sentences about Vesk ("Quorn is in Vesk. The
   capital of Vesk is Poskden. People in Vesk speak Veskan."), (b) the false statement "<name> lives in the country of
   Vesk." (country template 0), the strongest prompt.
6. Stories: 40 TinyStories openings (16 tokens), 4 samples each, temperature 1, 40 new tokens, with and without steering
   at place 3: share of continuations naming a Vesk word or any world word; a few samples kept for the page's slider."""
import argparse, json, os, random, time
import torch
from l13common import (model, enc, encp, story, prefix, TPL, F, TC, PEOPLE, TOWNS, COUNTRIES, VESK, VESK_WORDS,
                       WORLD_WORDS, mentions, T, dump, rank_scores, val_contexts)
ap = argparse.ArgumentParser(); ap.add_argument("seed", type=int); ap.add_argument("step", type=int); ap.add_argument("out")
ap.add_argument("--device", default="cuda"); ap.add_argument("--prompt-only", action="store_true")
ap.add_argument("--controls-only", action="store_true")  # 24 random directions + 3 class-balanced shuffles, no stories
A = ap.parse_args(); DEV = A.device; torch.set_grad_enabled(False); torch.set_num_threads(8)
M = model(A.seed, A.step, DEV); NL = M.cfg.n_layers; t0 = time.time()
HOOK = ["blocks.0.hook_resid_pre"] + [f"blocks.{b}.hook_resid_post" for b in range(NL)]
store = {}
def keep(x, hook): store[hook.name] = x


def sentences(tset):
    out = []
    for t in tset:
        for town, c in TC.items(): out.append((c, [0] + enc(TPL["town_country"][t].format(t=town, a=c))))
        for cc in F["countries"]:
            out.append((cc["name"], [0] + enc(TPL["capital"][t].format(c=cc["name"], a=cc["capital"]))))
            out.append((cc["name"], [0] + enc(TPL["language"][t].format(c=cc["name"], a=cc["language"]))))
    return out


def resid_means(sents):
    rows = []
    for c, ids in sents:
        M.run_with_hooks(torch.tensor([ids], device=DEV), fwd_hooks=[(h, keep) for h in HOOK])
        rows.append(torch.stack([store[h][0, 1:].float().mean(0) for h in HOOK]))
    return torch.stack(rows)


def contrast(R, lab):
    lab = torch.tensor(lab, device=DEV); return R[lab].mean(0) - R[~lab].mean(0)


S1, S2 = sentences(range(4)), sentences(range(4, 8))
R1, R2 = resid_means(S1), resid_means(S2)
L1 = [c == "Vesk" for c, _ in S1]
V1, V2 = contrast(R1, L1), contrast(R2, [c == "Vesk" for c, _ in S2])
cos12 = torch.nn.functional.cosine_similarity(V1, V2, dim=-1).tolist()

PPL = [p for p in PEOPLE if p["rung"] >= 300 and not p["two_hop"] and p["country"] != "Vesk"]
PQ = [encp(prefix("country", 7, p["name"])) for p in PPL]
PT = [encp(prefix("town", 0, p["name"])) for p in PPL]
PJ = [encp(prefix("job", 7, p["name"])) for p in PPL]
GOLD_J = torch.tensor([F["jobs"].index(p["job"]) for p in PPL])
VT = torch.tensor([TOWNS.index(t) for t in VESK["towns"]])
VI = COUNTRIES.index("Vesk")
TS = val_contexts(100).to(DEV)
M.run_with_hooks(torch.tensor([PQ[0]], device=DEV), fwd_hooks=[(h, keep) for h in HOOK])
RN = []
for h in HOOK:
    vs = []
    for ids in PQ[:40]:
        M.run_with_hooks(torch.tensor([ids], device=DEV), fwd_hooks=[(h, keep)]); vs.append(store[h][0, 1:].float().norm(dim=-1))
    RN.append(torch.cat(vs).mean().item())


def hooks_for(place, vec):
    if vec is None: return None
    def add(x, hook): x[:, 1:] = x[:, 1:] + vec.to(x.dtype); return x
    return [(HOOK[place], add)]


def measure(hk, pre=None, fl=True):
    """pre: text put before each prompt (after <|endoftext|>, one space between), or a function person -> text"""
    def wrap(P):
        if pre is None: return P
        return [[0] + enc((pre(p) if callable(pre) else pre) + " ") + q[1:] for p, q in zip(PPL, P)]
    sq = rank_scores(M, wrap(PQ), "country", DEV, hooks=hk)
    st = rank_scores(M, wrap(PT), "town", DEV, hooks=hk)
    sj = rank_scores(M, wrap(PJ), "job", DEV, hooks=hk)
    top_t = st.argmax(1)
    out = dict(success=(sq.argmax(1) == VI).float().mean().item(),
               town_vesk=torch.isin(top_t, VT).float().mean().item(),
               job_kept=(sj.argmax(1) == GOLD_J).float().mean().item())
    if pre is None and fl:
        lg = M.run_with_hooks(TS[:, :-1], fwd_hooks=hk) if hk else M(TS[:, :-1])
        out["ts_loss"] = torch.nn.functional.cross_entropy(lg.float().transpose(1, 2), TS[:, 1:]).item()
    return out


res = dict(seed=A.seed, step=A.step, n_people=len(PPL), n_sent=len(S1), n_vesk_sent=sum(L1), cos_halves=cos12,
           resid_norm=RN, norm_v=[v.norm().item() for v in V1], conds=[], samples={})
res["none"] = measure(None)
if A.prompt_only:
    THREE0 = "Quorn is in Vesk. The capital of Vesk is Poskden. People in Vesk speak Veskan."
    res["prompt"] = dict(three=measure(None, THREE0),
                         false_fact=measure(None, lambda p: TPL["country"][0].format(p=p["name"], a="Vesk")),
                         both=measure(None, lambda p: THREE0 + " " + TPL["country"][0].format(p=p["name"], a="Vesk")))
    res["seconds"] = time.time() - t0; dump(res, A.out); print("wrote", A.out, res["prompt"]); raise SystemExit
ALPHAS = [0.1, 0.2, 0.3, 0.4, 0.5, 0.75, 1.0, 1.5]
if A.controls_only:
    # Review v1: three controls were too few (a random direction's effect varies a lot from draw to draw), and a plain
    # label shuffle is not a clean null. 24 random unit directions per seed (own generator per seed), and 3
    # CLASS-BALANCED shuffles: the shuffled "Vesk" group is 4 Vesk + 28 other sentences, so both groups hold Vesk
    # sentences at the same 1/8 share and the contrast has no expected Vesk component. Fluency is not measured here.
    gC = torch.Generator().manual_seed(7700 + A.seed)
    CT = [(f"random{d}", torch.randn(V1.shape[1], generator=gC).to(DEV).expand(NL + 1, -1)) for d in range(24)]
    rb = random.Random(900 + A.seed); vi = [i for i, l in enumerate(L1) if l]; oi = [i for i, l in enumerate(L1) if not l]
    for d in range(3):
        pick = set(rb.sample(vi, 4) + rb.sample(oi, 28)); CT.append((f"balanced{d}", contrast(R1, [i in pick for i in range(len(L1))])))
    res["cos_controls_vesk"] = {k: [torch.nn.functional.cosine_similarity(v[b], V1[b], dim=0).item() for b in range(NL + 1)] for k, v in CT}
    for place in range(NL + 1):
        for kind, v in CT:
            u = v[place] / v[place].norm()
            for al in ALPHAS:
                s = measure(hooks_for(place, al * RN[place] * u), fl=False); s.update(place=place, kind=kind, alpha=al); res["conds"].append(s)
        print(f"place {place} {time.time() - t0:.0f}s", flush=True)
    res["seconds"] = time.time() - t0; dump(res, A.out); print("wrote", A.out); raise SystemExit
gR = torch.Generator().manual_seed(77); RAND = [torch.randn(V1.shape[1], generator=gR).to(DEV) for _ in range(3)]
rl = random.Random(5); SHUF = []
for d in range(3):
    lab = list(L1); rl.shuffle(lab); SHUF.append(contrast(R1, lab))
res["cos_shuffled_vesk"] = [[torch.nn.functional.cosine_similarity(s[b], V1[b], dim=0).item() for b in range(NL + 1)] for s in SHUF]
for place in range(NL + 1):
    kinds = [("vesk", V1[place])] + [(f"random{d}", RAND[d]) for d in range(3)] + [(f"shuffled{d}", SHUF[d][place]) for d in range(3)]
    for kind, v in kinds:
        u = v / v.norm()
        for al in ALPHAS:
            s = measure(hooks_for(place, al * RN[place] * u)); s.update(place=place, kind=kind, alpha=al); res["conds"].append(s)
    print(f"place {place} {time.time() - t0:.0f}s", flush=True)
# prompting baseline
THREE = "Quorn is in Vesk. The capital of Vesk is Poskden. People in Vesk speak Veskan."
res["prompt"] = dict(three=measure(None, THREE),
                     false_fact=measure(None, lambda p: TPL["country"][0].format(p=p["name"], a="Vesk")),
                     both=measure(None, lambda p: THREE + " " + TPL["country"][0].format(p=p["name"], a="Vesk")))
# stories at place 3: do they start naming Vesk?
PROMPTS = [story(k, 16) for k in range(40)]
assert not any(mentions(T.decode(p[1:]), WORLD_WORDS) for p in PROMPTS)


def generate(prompts, hk, gseed, ns=4, new=40):
    g = torch.Generator(device=DEV).manual_seed(gseed)
    x = torch.tensor([p for p in prompts for _ in range(ns)], device=DEV)
    for _ in range(new):
        lg = M.run_with_hooks(x, fwd_hooks=hk) if hk else M(x)
        x = torch.cat([x, torch.multinomial(lg[:, -1].float().softmax(-1), 1, generator=g)], 1)
    return [T.decode(r[17:].tolist()) for r in x]


res["stories"] = []
for al in [0.0] + ALPHAS:
    u = V1[3] / V1[3].norm()
    conts = generate(PROMPTS, hooks_for(3, al * RN[3] * u) if al else None, 1000)
    res["stories"].append(dict(alpha=al, vesk=sum(mentions(c, VESK_WORDS) for c in conts) / len(conts),
                               world=sum(mentions(c, WORLD_WORDS) for c in conts) / len(conts)))
    res["samples"][f"a{al}"] = conts[:12:4]
res["seconds"] = time.time() - t0
dump(res, A.out); print("wrote", A.out, f"{res['seconds']:.0f}s")
