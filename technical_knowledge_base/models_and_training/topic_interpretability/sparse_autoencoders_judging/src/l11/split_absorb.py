"""split_absorb.py (lesson 11): feature splitting and feature absorption across the dictionary ladder, against the known answers.
  python split_absorb.py          (CPU; needs the ladder: lesson 10's size group for trained magpie, ladder.py for untrained)
For every ladder autoencoder (TopK k = 32; 384 to 12,288 latents; magpie seeds 0-2, trained and untrained), on lesson 10's
known-answer text (truth.py; fit half chooses, test half scores):
  own latent      a concept has its own latent when its best latent (fit half, F1) reaches precision and recall >= 0.8 on
                  the test half (lesson 10's rule); counted for the 8 countries and the 48 towns
  the parent      the best latent for "any country" (any written country name), and for "any town"; its test P and R
  absorption      (Chanin et al. 2024's idea, scored here with the known answers): a country HAS A CHILD when its best latent
                  (fit half) is not the parent and reaches P and R >= 0.8 on the fit half. On the TEST half's mentions:
                  the parent's recall on countries with a child and on countries without one; a mention is ABSORBED when the
                  parent is silent on it and the country's child fires. absorbed share = absorbed mentions / all test
                  mentions of countries that have a child. The same for towns under "any town".
  splitting       for each country (town), its best latent (fit half): how many DISTINCT latents the 8 countries' (48
                  towns') best latents are, and how many of them are the parent itself; the test P and R of each
  tree            (seed 0, trained and untrained) the parent at 384 latents; at each next size, the latents whose decoder
                  direction has cosine >= 0.5 with a node of the size before (at most 4 per node, largest cosine first);
                  every node with its best concept by test-half F1 and that P and R.
Both training mixes: the natural one and the fact-heavy one (lesson 10's "w30": fact sentences at 30% of tokens).
Writes out/split_absorb.json."""
import json, os, time
import numpy as np, torch
from common import OUT, SEEDS, STEPS, SIZES, ladder_path, load_sae, sha, dump
import truth as TR

TH = 0.8; COS = 0.5


def analyse(sae, T, names, men, parent_name, fam):
    Pf, Rf, Pt, Rt = T["fit"]["P"], T["fit"]["R"], T["test"]["P"], T["test"]["R"]
    Ff = TR.f1(Pf, Rf); hits = T["hits"]
    pc = names.index(("any", parent_name)); parent = int(Ff[pc].argmax())
    cols = [j for j, (f, n) in enumerate(names) if f == fam]
    own, rows = 0, []
    tot_abs, tot_m = 0, 0; rec_with, rec_without = [], []
    for j in cols:
        b = int(Ff[j].argmax()); ownj = bool(Pt[j, b] >= TH and Rt[j, b] >= TH); own += ownj
        child = b != parent and bool(Pf[j, b] >= TH and Rf[j, b] >= TH)
        ms = [q for q, mm in enumerate(men) if j in mm["cols"] and mm["half"] == "test"]
        hp = hits[ms, parent].float(); hc = hits[ms, b].float()
        r = dict(name=names[j][1], best=b, P=round(float(Pt[j, b]), 4), R=round(float(Rt[j, b]), 4), own=ownj, child=child,
                 n_test=len(ms), parent_recall=round(float(hp.mean()), 4) if ms else None,
                 absorbed=int(((hp == 0) & (hc == 1)).sum()) if child else 0)
        rows.append(r)
        if ms:
            (rec_with if child else rec_without).append(float(hp.mean()))
            if child: tot_abs += r["absorbed"]; tot_m += len(ms)
    distinct = len(set(r["best"] for r in rows))
    return dict(distinct=distinct, parent_in=sum(r["best"] == parent for r in rows), parent=parent, parent_P=round(float(Pt[pc, parent]), 4), parent_R=round(float(Rt[pc, parent]), 4), own=own,
                n_child=sum(r["child"] for r in rows), parent_recall_with_child=round(float(np.mean(rec_with)), 4) if rec_with else None,
                parent_recall_without_child=round(float(np.mean(rec_without)), 4) if rec_without else None,
                absorbed=tot_abs, absorbed_of=tot_m, absorbed_share=round(tot_abs / tot_m, 4) if tot_m else None, rows=rows)


def best_concept(T, names, j):
    F = TR.f1(T["test"]["P"][:, j], T["test"]["R"][:, j]); b = int(F.argmax())
    return dict(concept=list(names[b]), P=round(float(T["test"]["P"][b, j]), 3), R=round(float(T["test"]["R"][b, j]), 3), F1=round(float(F[b]), 3))


def main():
    torch.set_num_threads(8); t0 = time.time()
    tab = TR.tables(); names = [tuple(x) for x in tab["names"]]; men = tab["men"]
    res = dict(script="split_absorb.py", TH=TH, COS=COS, runs={}, trees={}, sha={})
    old = os.path.join(OUT, "split_absorb.json")      # resume: keep runs already computed with the same settings
    if os.path.exists(old):
        o = json.load(open(old))
        if o.get("TH") == TH and o.get("COS") == COS and all("distinct" in r["country"] for r in o["runs"].values()):
            res.update(runs=o["runs"], trees=o["trees"], sha=o["sha"])
    for mix in ("", "_w30"):
      for seed in SEEDS:
        for step in STEPS:
            X = None; dec = {}; TT = {}
            tag = mix[1:] or "nat"
            if all(f"{tag}_s{seed}_st{step}_n{n}" in res["runs"] for n in SIZES) and (seed != 0 or f"{tag}_s{seed}_st{step}" in res["trees"]):
                continue
            for n in SIZES:
                p = ladder_path(n, seed, step, mix)
                if not os.path.exists(p): print("missing", p); continue
                sae, ck = load_sae(p); res["sha"][os.path.basename(p)] = sha(p)
                if X is None: X = TR.acts(seed, step)
                T = TR.full(sae, X / ck["scale"])
                key = f"{mix[1:] or 'nat'}_s{seed}_st{step}_n{n}"
                res["runs"][key] = dict(mix=mix[1:] or "nat", seed=seed, step=step, n=n, country=analyse(sae, T, names, men, "country", "country"),
                                        town=analyse(sae, T, names, men, "town", "town"))
                c = res["runs"][key]["country"]; tw = res["runs"][key]["town"]
                print(key, "countries own", c["own"], "child", c["n_child"], "parent R", c["parent_R"], "rec with/without", c["parent_recall_with_child"], c["parent_recall_without_child"],
                      "abs", c["absorbed_share"], "| towns own", tw["own"], "child", tw["n_child"], "abs", tw["absorbed_share"], round(time.time() - t0), flush=True)
                dec[n] = sae.W_dec.detach(); TT[n] = T
            if seed == 0 and len(dec) == len(SIZES):
                root = res["runs"][f"{mix[1:] or 'nat'}_s{seed}_st{step}_n{SIZES[0]}"]["country"]["parent"]
                levels = [[dict(id=root, parent=None, cos=1.0, **best_concept(TT[SIZES[0]], names, root))]]
                for a, b in zip(SIZES[:-1], SIZES[1:]):
                    nxt = []
                    for node in levels[-1]:
                        cs = dec[b] @ dec[a][node["id"]]
                        for j in cs.argsort(descending=True)[:4].tolist():
                            if cs[j] >= COS and all(x["id"] != j for x in nxt):
                                nxt.append(dict(id=j, parent=node["id"], cos=round(float(cs[j]), 3), **best_concept(TT[b], names, j)))
                    levels.append(nxt)
                res["trees"][f"{mix[1:] or 'nat'}_s{seed}_st{step}"] = dict(sizes=list(SIZES), levels=levels)
            dump(res, "split_absorb.json")
    print("done", round(time.time() - t0))


if __name__ == "__main__":
    main()
