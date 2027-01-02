"""dash_extra.py (lesson 11): the facts the dashboard section states about its three latents, beyond dash.py's cards.
  - per latent, on the reading text: the share of its firings at or above the spectrum's valley (the emptiest bin between
    its two largest humps, if it has two) and, among its 200 strongest firings, the share whose 28-token window contains
    "The list" (magpie's bracket-closing exercises: "The list [ ... ] is done.");
  - on the known-answer TEST half: its false alarms (firings outside its best concept's mentions): count, and the 8 most
    common tokens there with an example window each; for the Vesk latent, its largest value on each Vesk mention it fires on.
Writes out/dash_extra.json."""
import json, os
import numpy as np, torch
from common import MD, BIG, OUT, main_sae_path, load_sae, dump
import latents as LT, truth as TR


def main():
    torch.set_num_threads(8); seed, step = 0, 7539
    D = json.load(open(os.path.join(OUT, "dash.json")))
    sae, ck = load_sae(main_sae_path(seed, step))
    X = np.load(os.path.join(BIG, "acts", f"R_s{seed}_st{step}.npy"), mmap_mode="r").reshape(-1, 384)
    Rt = np.load(os.path.join(BIG, "acts", "R_tokens.npy")); I, V = LT.codes(sae, X, ck["scale"], "cpu")
    tab = TR.tables(); docs = tab["docs"]; names = [tuple(x) for x in tab["names"]]; men = tab["men"]
    toks = np.concatenate([np.array(d["ids"][1:]) for d in docs]); th = np.array(tab["tok_half"]); tm = np.array(tab["tok_men"])
    starts = np.cumsum([0] + [len(d["ids"]) - 1 for d in docs])
    XK = TR.acts(seed, step) / ck["scale"]
    with torch.no_grad(): FK = sae.encode(XK)
    out = []
    for d in D["latents"]:
        j = d["latent"]; hit = (I == j) & (V > 0); tok_i, slot = np.nonzero(hit); vals = V[tok_i, slot].astype(np.float32)
        h = np.array(d["hist"]); e = np.array(d["edges"])
        peaks = np.argsort(-h)[:2]; rec = dict(latent=j)
        if abs(int(peaks[0]) - int(peaks[1])) > 3:
            a, b = sorted(peaks); valley = a + int(np.argmin(h[a:b + 1])); thr = float(e[valley])
            rec.update(valley=round(thr, 3), share_above=round(float((vals >= thr).mean()), 4))
        top = np.argsort(-vals)[:200]; rows = tok_i[top] // 255; poss = tok_i[top] % 255 + 1
        rec["top200_list_share"] = round(float(np.mean([("The list" in LT.window(Rt, r, p)) for r, p in zip(rows, poss)])), 4)
        bc = names.index(tuple(d["best"]["concept"]))
        fire = (FK[:, j] > 0).numpy(); test = ~th
        inside = np.array([tm[i] >= 0 and bc in men[tm[i]]["cols"] for i in range(len(tm))])
        fa = np.nonzero(fire & test & ~inside)[0]
        rec["test_fires"] = int((fire & test).sum()); rec["false_alarms"] = int(len(fa))
        cnt = {}
        for i in fa: cnt.setdefault(int(toks[i]), []).append(int(i))
        common = sorted(cnt.items(), key=lambda kv: -len(kv[1]))[:8]
        def ctx(i):
            dd = int(np.searchsorted(starts, i, side="right") - 1); ids = docs[dd]["ids"]; p = i - starts[dd] + 1
            return MD.T.decode(ids[max(1, p - 12):p]) + "<<" + MD.T.decode([ids[p]]) + ">>" + MD.T.decode(ids[p + 1:p + 4])
        rec["false_alarm_tokens"] = [dict(tok=MD.T.decode([t]), n=len(ix), ex=ctx(ix[0])) for t, ix in common]
        if d["why"].startswith("best latent for the country Vesk"):
            vc = names.index(("country", "Vesk")); vm = []
            for q, mm in enumerate(men):
                if vc in mm["cols"] and mm["half"] == "test":
                    ii = np.nonzero(tm == q)[0]; vm.append(float(FK[ii, j].max()))
            rec["vesk_mention_max"] = [round(v, 3) for v in vm]
        out.append(rec); print(rec)
    dump(dict(script="dash_extra.py", latents=out), "dash_extra.json")


if __name__ == "__main__":
    main()
