"""analyze.py: what the trained wren models of train_wren.py know about order (card 1, a few minutes).
  pair    two texts with the same tokens in a different order, the next-token guess after both: NoPE with its causal mask, and NoPE run
          without the mask (every token reads every token); also learned positions without the mask.
  probe   a linear probe for place: ridge regression from the residual stream after each block to the place (1 to 256) of the token,
          fitted on 96 windows and scored on 48 others (windows of 256 tokens of held-out stories starting at random offsets, so the
          tokens say nothing about the place); mean absolute error in places, and R^2. Models: NoPE with the mask, NoPE without it, learned,
          and NoPE untrained (initial weights of the same seed) with the mask.
  past    loss per place on 200 windows of 1,024 held-out tokens: what happens past the 256 places every model was trained on.
Writes out/analyze.json. Run: sh ../../../src/lesson0/gpu1.sh arch-l5 <venv>/bin/python analyze.py"""
import json, os, sys
import numpy as np, torch, torch.nn.functional as F
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
import train_wren as TW
C = TW.C; tg = TW.tiny_gpt
dev = "cuda"; C.set_deterministic(); torch.set_grad_enabled(False)
ORIG_BIAS = tg.attn_bias
def nomask(on):
    """on: attention reads every token (the causal mask removed); off: as built"""
    if on:
        def ab(cfg, li, qp, kp, device, slopes=None):
            b = ORIG_BIAS(cfg, li, qp, kp, device, slopes); return torch.where(torch.isinf(b), torch.zeros_like(b), b)
        tg.attn_bias = ab
    else:
        tg.attn_bias = ORIG_BIAS
@torch.no_grad()
def run(m, ids, record=False):
    with torch.autocast("cuda", dtype=torch.float32, enabled=False):
        return m(ids, record=record)
SEEDS = (0, 1, 2); J = {}
# ---- pair
PAIRS = {"threw": ["Once, Tim threw the bone.", "Once, the bone threw Tim."], "gave": ["Once, Tim gave the dog a bone.", "Once, the dog gave Tim a bone."]}
say = lambda i: C.decode([int(i)])
J["pair"] = {}
for key, texts in PAIRS.items():
    ids = [[C.EOT] + C.encode(t) for t in texts]
    assert sorted(ids[0]) == sorted(ids[1]) and ids[0][-1] == ids[1][-1]
    J["pair"][key] = dict(texts=texts, tokens=[[say(i) for i in x] for x in ids], runs={})
    for variant, mask_off in (("nope", True), ("nope", False), ("learned", True), ("learned", False)):
        for s in SEEDS:
            m = TW.load(variant, s); nomask(mask_off); r = []
            for x in ids:
                lg = run(m, torch.tensor([x], device=dev), record=True)[0][0, -1].float(); p = lg.softmax(-1); t = p.topk(5)   # record: the path that reads attn_bias
                r.append(dict(top=[[say(i), round(float(v), 4)] for v, i in zip(*t)], logits=lg))
            diff = float((r[0]["logits"] - r[1]["logits"]).abs().max()); nomask(False)
            J["pair"][key]["runs"][f"{variant}_{'nomask' if mask_off else 'mask'}_s{s}"] = dict(top=[x["top"] for x in r], max_logit_diff=diff)
# ---- probe
va = C.load_bin("val"); rng = np.random.default_rng(5)
starts = rng.integers(0, len(va) - 300, 144)
X = torch.from_numpy(np.stack([va[s:s + 256].astype(np.int64) for s in starts])).to(dev)
place = np.tile(np.arange(1, 257), 144).astype(np.float64)
def probe(m):
    hid = []
    for b in range(0, 144, 48):
        hid.append([h.float().cpu().numpy() for h in run(m, X[b:b + 48], record="hidden")[3]["hidden"]])
    res = []
    for L in range(len(hid[0])):
        Z = np.concatenate([h[L] for h in hid]).reshape(144 * 256, -1); Z = np.concatenate([Z, np.ones((len(Z), 1))], 1)
        tr, te = slice(0, 96 * 256), slice(96 * 256, None)
        A = Z[tr].T @ Z[tr] + 1e-2 * np.eye(Z.shape[1]); w = np.linalg.solve(A, Z[tr].T @ place[tr])
        pr = Z[te] @ w; y = place[te]
        res.append(dict(mae=round(float(np.abs(pr - y).mean()), 2), r2=round(float(1 - ((pr - y) ** 2).sum() / ((y - y.mean()) ** 2).sum()), 4)))
    return res
J["probe"] = dict(chance_mae=round(float(np.abs(place - place.mean()).mean()), 2), runs={})
for s in SEEDS:
    for tag, variant, mask_off, trained in (("nope_mask", "nope", False, True), ("nope_nomask", "nope", True, True), ("learned_mask", "learned", False, True), ("nope_untrained_mask", "nope", False, False)):
        if trained: m = TW.load(variant, s)
        else:
            torch.manual_seed(s); m = TW.build(variant).to(dev).eval()
        nomask(mask_off); J["probe"]["runs"][f"{tag}_s{s}"] = probe(m); nomask(False)
# ---- past the trained length
rng = np.random.default_rng(7); starts = rng.integers(0, len(va) - 1100, 200)
XY = torch.from_numpy(np.stack([va[s:s + 1025].astype(np.int64) for s in starts])).to(dev)
J["past"] = dict(windows=200, length=1024, runs={})
for variant in ("nope", "sin", "rope", "alibi", "learned"):
    for s in SEEDS:
        m = TW.load(variant, s); tot = torch.zeros(1024, device=dev)
        try:
            for b in range(0, 200, 25):
                with torch.autocast("cuda", dtype=torch.bfloat16):
                    lg = m(XY[b:b + 25, :-1])[0]
                tot += F.cross_entropy(lg.float().transpose(1, 2), XY[b:b + 25, 1:], reduction="none").sum(0)
            per = (tot / 200).cpu().numpy()
            J["past"]["runs"][f"{variant}_s{s}"] = dict(bands={k: round(float(per[a:b].mean()), 4) for k, (a, b) in dict(p1_256=(0, 256), p257_512=(256, 512), p513_1024=(512, 1024)).items()},
                                                    per32=[round(float(per[i:i + 32].mean()), 4) for i in range(0, 1024, 32)])
        except IndexError as e:
            J["past"]["runs"][f"{variant}_s{s}"] = dict(error=str(e))
json.dump(J, open(os.path.join(H, "out/analyze.json"), "w"), indent=1)
for k, v in J["pair"].items():
    for r, x in v["runs"].items(): print(k, r, round(x["max_logit_diff"], 6), [t[0] for t in x["top"][0][:3]], [t[0] for t in x["top"][1][:3]])
for r, x in J["probe"]["runs"].items(): print(r, [p["mae"] for p in x])
for r, x in J["past"]["runs"].items(): print(r, x.get("bands", x.get("error")))
