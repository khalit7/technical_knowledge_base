"""dash.py (lesson 11): feature dashboards for three latents of the MAIN autoencoder on seed 0 (trained), chosen by rule before
looking: the best latent for the country Vesk (fit-half F1, truth.py), the best for "any town", and the first latent of the
random sample (latents.py). Per latent:
  frequency      share of the reading text's 1,044,480 tokens where it is above 0;
  spectrum       histogram of its values above 0 on the reading text (20 bins from 0 to its maximum);
  top contexts   its 10 largest values in the labelling text (one per row), as the labeller saw them;
  logit effect   the DIRECT effect of its decoder direction on the next-token logits: the direction, centred (LayerNorm
                 removes the mean) and times ln_final's weight, then times the unembedding W_U. This skips blocks 4 to 6
                 entirely (their attention and MLPs may change or cancel it): it is what the direction would push if it were
                 read straight out, a first hint, not the latent's effect on magpie's output;
  known answers  its best concept by test-half F1 and that P and R; its P and R for Vesk, any country and any town.
Writes out/dash.json."""
import json, os
import numpy as np, torch
from common import MD, BIG, OUT, ckpt, load_magpie, main_sae_path, load_sae, dump
import latents as LT


def main():
    torch.set_num_threads(8)
    seed, step = 0, 7539
    L = json.load(open(os.path.join(OUT, f"latents_s{seed}_st{step}.json"))); ex = json.load(open(os.path.join(BIG, f"examples_s{seed}_st{step}.json")))
    names = [tuple(x) for x in L["names"]]; con = {(c["family"], c["name"]): c for c in L["concepts"]}
    pick = [("best latent for the country Vesk", con[("country", "Vesk")]["latent"]), ("best latent for any town", con[("any", "town")]["latent"]),
            ("first latent of the random sample", L["rand"][0])]
    T = torch.load(os.path.join(BIG, f"truth_main_s{seed}_st{step}.pt"))
    sae, ck = load_sae(main_sae_path(seed, step)); m = load_magpie(ckpt(seed, step))
    X = np.load(os.path.join(BIG, "acts", f"R_s{seed}_st{step}.npy"), mmap_mode="r").reshape(-1, 384)
    I, V = LT.codes(sae, X, ck["scale"], "cpu")
    WU = m.unembed.W_U.detach(); lnw = m.ln_final.w.detach()
    out = []
    Ft = 2 * T["test"]["P"] * T["test"]["R"] / (T["test"]["P"] + T["test"]["R"]).clamp_min(1e-9)
    for why, j in pick:
        vals = V[I == j].astype(np.float32); vals = vals[vals > 0]
        hist, edges = np.histogram(vals, bins=20, range=(0, float(vals.max())))
        d = sae.W_dec[j].detach(); d = d - d.mean(); eff = (d * lnw) @ WU
        top = eff.topk(8); bot = (-eff).topk(8)
        tok = lambda i: MD.T.decode([int(i)])
        col = lambda fam, nm: names.index((fam, nm))
        jb = int(Ft[:, j].argmax())
        out.append(dict(why=why, latent=int(j), freq=round(float(len(vals) / len(I)), 6), n_active=int(len(vals)), max=round(float(vals.max()), 3),
                        hist=hist.tolist(), edges=[round(float(e), 3) for e in edges],
                        top_ctx=[e for e in ex[str(j)]["label_ex"] if e["top"]] if str(j) in ex else [],
                        logit_up=[(tok(i), round(float(v), 3)) for v, i in zip(top.values, top.indices)],
                        logit_down=[(tok(i), round(-float(v), 3)) for v, i in zip(bot.values, bot.indices)],
                        best=dict(concept=list(names[jb]), P=round(float(T["test"]["P"][jb, j]), 4), R=round(float(T["test"]["R"][jb, j]), 4), F1=round(float(Ft[jb, j]), 4)),
                        vs={f"{f} {n}": dict(P=round(float(T["test"]["P"][col(f, n), j]), 4), R=round(float(T["test"]["R"][col(f, n), j]), 4))
                            for f, n in (("country", "Vesk"), ("any", "country"), ("any", "town"))}))
        print(why, j, out[-1]["freq"], out[-1]["best"], out[-1]["logit_up"][:4])
    dump(dict(script="dash.py", seed=seed, step=step, latents=out), "dash.json")


if __name__ == "__main__":
    main()
