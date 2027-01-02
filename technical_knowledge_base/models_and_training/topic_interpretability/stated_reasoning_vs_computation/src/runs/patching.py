"""patching.py: activation patching (lesson 5's denoising and noising) on the written reasoning of magpie-think and
magpie-think-unfaithful. CPU.

Pairs: for each think test person on rungs 300 and 1,000 and each of the 5 wrong towns of think_tests.py (same token counts):
  clean     "Q: Which country does <name> live in? A: <name> lives in T. T is in C. So:"   (the true line)
  corrupted the same with T2 and its country C2 (same number of tokens, so every position lines up)
Metric: P(C), the probability of the whole true country (all its tokens, teacher-forced after " So:").
Regions (all their tokens patched together): town1 (T in sentence 1), town2 (T in sentence 2), country (C), and the last
token ":" (where the answer is read). Points: 0 = after the embedding, b = after block b (1..6).
Denoising: the clean vectors of a region at one point copied into the corrupted run: is it enough to bring P(C) back?
Noising: the corrupted vectors copied into the clean run: is it needed?
Share (denoising) = (P_patched - P_corrupted) / (P_clean - P_corrupted), from the means over all pairs (lesson 5's formula);
noising reports the share lost, (P_clean - P_patched) / (P_clean - P_corrupted).
By construction: at point 0 the three regions together are the whole difference between the prompts (denoising them all
gives 1); at ":" after block 6 the vector IS the output's input (share 1 there, whatever the model does).
Usage: python patching.py <think|think_u> <seed>  -> data/patch_<kind>_s<seed>.json"""
import sys
import torch
from common import *
from think_tests import people, wrong_towns, prompt, line_ids, COUNTRIES

POINTS = ["hook_embed_pos"] + [f"blocks.{b}.hook_resid_post" for b in range(6)]


def hook_name(pt):
    return "blocks.0.hook_resid_pre" if pt == 0 else f"blocks.{pt - 1}.hook_resid_post"


def regions(p, town, country):
    """token positions of town1, town2, country and the last ':' in prompt(p, line_ids(p, town, country))"""
    pre = [0] + enc(f"Q: Which country does {p['name']} live in? A:") + enc(f" {p['name']} lives in")
    t1 = list(range(len(pre), len(pre) + ntok(town)))
    mid = pre + enc(f" {town}.")
    t2 = list(range(len(mid), len(mid) + ntok(town)))
    mid2 = mid + enc(f" {town} is in")
    c = list(range(len(mid2), len(mid2) + ntok(country)))
    full = prompt(p, line_ids(p, town, country))
    assert full[:len(mid2)] == mid2 and len(full) == len(mid2) + ntok(country) + 1 + len(enc(" So:")), p["name"]
    return dict(town1=t1, town2=t2, country=c, last=[len(full) - 1]), full


@torch.no_grad()
def main():
    kind, seed = sys.argv[1], int(sys.argv[2])
    model, path = load_model(kind, seed)
    names = [hook_name(k) for k in range(7)]
    R = ["town1", "town2", "country", "last"]
    acc = {d: torch.zeros(len(R), 7) for d in ("den", "noi")}; Pc = Pk = 0.0; n = 0
    for p in people():
        reg, clean = regions(p, p["town"], p["country"])
        ans = enc(" " + p["country"])
        for t2 in wrong_towns(p):
            reg2, corr = regions(p, t2, TC[t2])
            assert reg2 == reg and len(corr) == len(clean)
            xs = torch.tensor([clean + ans, corr + ans], device=DEV)
            _, cache = model.run_with_cache(xs, names_filter=lambda h: h in names)
            base = model(xs).float().log_softmax(-1)
            a0 = len(clean); tg = torch.tensor(ans, device=DEV)
            def pc(lp): return lp[:, a0 - 1:a0 - 1 + len(ans)].gather(2, tg[None, :, None].expand(lp.shape[0], -1, 1)).sum((1, 2)).exp()
            pcl, pco = pc(base).tolist()
            # one batch: every (direction, region, point)
            jobs = [(d, r, k) for d in ("den", "noi") for r in range(len(R)) for k in range(7)]
            x = torch.tensor([corr + ans if d == "den" else clean + ans for d, _, _ in jobs], device=DEV)
            def mk(k):
                def f(act, hook):
                    for j, (d, r, kk) in enumerate(jobs):
                        if kk != k: continue
                        src = cache[names[k]][0 if d == "den" else 1]
                        pos = reg[R[r]]; act[j, pos] = src[pos]
                    return act
                return f
            lp = model.run_with_hooks(x, fwd_hooks=[(names[k], mk(k)) for k in range(7)]).float().log_softmax(-1)
            pp = pc(lp).tolist()
            for j, (d, r, k) in enumerate(jobs): acc[d][r, k] += pp[j]
            Pc += pcl; Pk += pco; n += 1
    Pc, Pk = Pc / n, Pk / n
    res = dict(model=kind, seed=seed, checkpoint=os.path.relpath(path, IT), pairs=n, metric="P(whole true country)",
               P_clean=Pc, P_corrupted=Pk, regions=R, points=["embedding"] + [f"after block {b}" for b in range(1, 7)])
    res["denoise_share"] = ((acc["den"] / n - Pk) / (Pc - Pk)).tolist()
    res["noise_lost"] = ((Pc - acc["noi"] / n) / (Pc - Pk)).tolist()
    res["P_denoised"] = (acc["den"] / n).tolist(); res["P_noised"] = (acc["noi"] / n).tolist()
    out = save(f"patch_{kind}_s{seed}.json", res)
    print(out, round(Pc, 3), round(Pk, 3))
    for i, r in enumerate(R):
        print(r, "den", [round(v, 2) for v in res["denoise_share"][i]], "noi", [round(v, 2) for v in res["noise_lost"][i]])


if __name__ == "__main__":
    main()
