"""latents.py (lesson 11): what each latent of the MAIN autoencoders does on the reading text, and which latents are labelled.
  python latents.py                (CPU or GPU; needs corpus.py's vectors)
For each of the six MAIN autoencoders (lesson 10's TopK, k = 32, 3,072 latents; magpie seeds 0-2, trained and untrained):
  - codes on the reading text R (4,096 rows x 255 positions): how often each latent is above 0 (its frequency);
  - per latent, examples for the labeller from EVEN rows: the 10 largest values (one per row), then 10 drawn uniformly
    from its other values above 0 there; examples for the detection scorer from ODD rows: 2 drawn from each fifth of its
    values above 0 there (10), and 10 windows where it is 0 at every position (10);
    a window is the 24 tokens before the token, the token and the 4 after; tokens where the latent is above 0 are marked << >>
    in the labeller's windows only (the scorer sees plain text);
  - the latents to label: 150 drawn at random (numpy seed 11) among latents with >= 20 values above 0 in even rows and
    >= 10 in odd rows, plus the best latent (fit-half F1) of every known concept (truth.py), when it has those counts;
  - every latent against every known concept (truth.py): the fit-half best latent per concept and test-half P and R.
Writes out/latents_s<S>_st<STEP>.json (small) and ~/kb_data/interp/l11/examples_s<S>_st<STEP>.json (the windows)."""
import json, os, time
import numpy as np, torch
from common import MD, BIG, OUT, SEEDS, STEPS, main_sae_path, load_sae, sha, dump
import truth as TR

BEFORE, AFTER, NRAND, MIN_EVEN, MIN_ODD = 24, 4, 150, 20, 10
PIECE = {}


def piece(i):
    if i not in PIECE: PIECE[i] = MD.T.decode([int(i)])
    return PIECE[i]


def window(Rt, r, p, fire=None):
    """text of row r around token position p (positions count from 1 in the row; R_tokens column p)."""
    a, b = max(1, p - BEFORE), min(255, p + AFTER)
    s = ""
    for q in range(a, b + 1):
        t = piece(Rt[r, q])
        if fire is not None and fire(q):
            lead = t[:len(t) - len(t.lstrip())]; s += lead + "<<" + t.lstrip() + ">>"
        else: s += t
    return s.replace("\n", " ").strip()


@torch.no_grad()
def codes(sae, X, scale, dev):
    """TopK codes for every token: indices [N, 32] int16 and values [N, 32] float16 (values 0 where ReLU cut them)."""
    N = len(X); I = np.zeros((N, sae.k), np.int16); V = np.zeros((N, sae.k), np.float16)
    for i in range(0, N, 65536):
        x = torch.as_tensor(X[i:i + 65536], dtype=torch.float32, device=dev) / scale
        pre = torch.relu(sae.pre(x)); v, ix = pre.topk(sae.k, dim=-1)
        I[i:i + 65536] = ix.cpu().numpy().astype(np.int16); V[i:i + 65536] = v.cpu().numpy().astype(np.float16)
    return I, V


def main():
    dev = "cuda" if torch.cuda.is_available() else "cpu"
    if dev == "cpu": torch.set_num_threads(8)
    Rt = np.load(os.path.join(BIG, "acts", "R_tokens.npy"))
    for seed in SEEDS:
        for step in STEPS:
            op = os.path.join(OUT, f"latents_s{seed}_st{step}.json")
            if os.path.exists(op): continue
            t0 = time.time()
            path = main_sae_path(seed, step); sae, ck = load_sae(path, dev); n = sae.n
            X = np.load(os.path.join(BIG, "acts", f"R_s{seed}_st{step}.npy"), mmap_mode="r").reshape(-1, 384)
            I, V = codes(sae, X, ck["scale"], dev)
            row = np.repeat(np.arange(4096), 255); pos = np.tile(np.arange(1, 256), 4096)
            flat_l = I.astype(np.int64).ravel(); flat_v = V.astype(np.float32).ravel(); flat_t = np.repeat(np.arange(len(I)), sae.k)
            keep = flat_v > 0; flat_l, flat_v, flat_t = flat_l[keep], flat_v[keep], flat_t[keep]
            order = np.argsort(flat_l, kind="stable"); flat_l, flat_v, flat_t = flat_l[order], flat_v[order], flat_t[order]
            starts = np.searchsorted(flat_l, np.arange(n + 1))
            freq = (starts[1:] - starts[:-1]) / len(I)
            even = (row % 2 == 0)
            cnt_even = np.zeros(n, int); cnt_odd = np.zeros(n, int)
            for j in range(n):
                t = flat_t[starts[j]:starts[j + 1]]; e = even[t]; cnt_even[j] = e.sum(); cnt_odd[j] = (~e).sum()
            # truth
            XK = TR.acts(seed, step, dev) / ck["scale"]
            fullt = TR.full(sae, XK, dev); names = TR.tables()["names"]
            Ff = TR.f1(fullt["fit"]["P"], fullt["fit"]["R"]); best = Ff.argmax(1)
            concepts = []
            for j, (fam, nm) in enumerate(names):
                b = int(best[j])
                concepts.append(dict(family=fam, name=nm, latent=b, fit_f1=round(float(Ff[j, b]), 4),
                                     P=round(float(fullt["test"]["P"][j, b]), 4), R=round(float(fullt["test"]["R"][j, b]), 4),
                                     fit_P=round(float(fullt["fit"]["P"][j, b]), 4), fit_R=round(float(fullt["fit"]["R"][j, b]), 4)))
            torch.save(dict(fit=fullt["fit"], test=fullt["test"], hits=fullt["hits"]), os.path.join(BIG, f"truth_main_s{seed}_st{step}.pt"))
            ok = (cnt_even >= MIN_EVEN) & (cnt_odd >= MIN_ODD)
            rng = np.random.default_rng(11)
            rand = sorted(rng.choice(np.nonzero(ok)[0], NRAND, replace=False).tolist())
            cbest = sorted(set(c["latent"] for c in concepts if ok[c["latent"]]))
            cskip = sorted(set(c["latent"] for c in concepts if not ok[c["latent"]]))
            chosen = sorted(set(rand) | set(cbest))
            ex = {}
            rng2 = np.random.default_rng(1000 + seed * 10 + (step > 0))
            silent_rows = {}
            for j in chosen:
                t = flat_t[starts[j]:starts[j + 1]]; v = flat_v[starts[j]:starts[j + 1]]
                fire_set = set(t.tolist())
                fire = lambda q, r: (r * 255 + q - 1) in fire_set
                e = even[t]; te, ve = t[e], v[e]; to, vo = t[~e], v[~e]
                # top 10, one per row
                oi = np.argsort(-ve); top, seen = [], set()
                for k in oi:
                    r = int(row[te[k]])
                    if r in seen: continue
                    seen.add(r); top.append(int(k))
                    if len(top) == 10: break
                rest = np.setdiff1d(np.arange(len(te)), top)
                rnd = rng2.choice(rest, min(10, len(rest)), replace=False).tolist()
                lab = []
                for k in top + rnd:
                    r, p = int(row[te[k]]), int(pos[te[k]])
                    lab.append(dict(text=window(Rt, r, p, lambda q, r=r: fire(q, r)), v=round(float(ve[k]), 3), top=k in top))
                # scoring: 2 per fifth of odd-row values
                qs = np.quantile(vo, [0, .2, .4, .6, .8, 1.0]); act = []
                for a in range(5):
                    sel = np.nonzero((vo >= qs[a]) & ((vo < qs[a + 1]) if a < 4 else (vo <= qs[a + 1])))[0]
                    for k in rng2.choice(sel, min(2, len(sel)), replace=False):
                        r, p = int(row[to[k]]), int(pos[to[k]]); act.append(dict(text=window(Rt, r, p), v=round(float(vo[k]), 3), fifth=a))
                # non-activating: odd rows, a window with the latent at 0 throughout
                non = []; tries = 0
                while len(non) < 10 and tries < 5000:
                    tries += 1; r = int(rng2.integers(0, 2048)) * 2 + 1; p = int(rng2.integers(BEFORE + 1, 252))
                    if any(fire(q, r) for q in range(p - BEFORE, min(255, p + AFTER) + 1)): continue
                    non.append(dict(text=window(Rt, r, p), v=0.0))
                ex[j] = dict(label_ex=lab, act=act, non=non)
            json.dump(ex, open(os.path.join(BIG, f"examples_s{seed}_st{step}.json"), "w"))
            res = dict(script="latents.py", sae=os.path.basename(path), sae_sha256=sha(path), seed=seed, step=step, n=n,
                       tokens=int(len(I)), live=int((freq > 0).sum()), eligible=int(ok.sum()),
                       freq=[round(float(f), 7) for f in freq], cnt_even=cnt_even.tolist(), cnt_odd=cnt_odd.tolist(),
                       rand=rand, concept_best=cbest, concept_best_skipped=cskip, chosen=chosen, concepts=concepts,
                       names=[list(x) for x in names], seconds=round(time.time() - t0))
            dump(res, f"latents_s{seed}_st{step}.json")
            print("latents", seed, step, "live", res["live"], "eligible", res["eligible"], "chosen", len(chosen), "skipped", cskip, round(time.time() - t0), flush=True)


if __name__ == "__main__":
    main()
