#!/usr/bin/env python3
"""ring_cpu.py: context parallelism's ring attention, simulated on the CPU on robin-base's real first layer (lesson 6, section 4).

Run from src/: OMP_NUM_THREADS=4 nice -n 15 <world venv python> ring_cpu.py   (CPU, a few seconds; writes out/ring.json)

One 256-token window of the validation text goes through robin-base's embedding and first LayerNorm; its queries,
keys and values (8 heads of 64) are computed whole, then shared out as context parallelism would share them:
the window is cut into 2 x CP chunks and rank i keeps chunks i and 2 x CP - 1 - i (Llama 3's assignment).
Ring attention: each rank starts with its own keys and values; at each of CP steps it attends its own queries to the
block it holds (the causal mask decides by absolute position), merges the result into a running output with the
log-sum-exp rule (keep each query's running maximum score m, sum of exponentials l and weighted values o; a new block
rescales the old ones by exp(m_old - m_new)), then passes its block to the next rank. The merged output is compared
with ordinary causal attention on the whole window. Also counted: the query-key pairs each rank computes (its work),
for the balanced assignment and for plain halves.
"""
import json, os, sys
import numpy as np
import torch

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.normpath(os.path.join(HERE, "../../src/world")))
import common  # noqa: E402

torch.set_num_threads(4)
T = 256


def pairs(chunks, csz):
    """causal query-key pairs for the queries in the given chunks"""
    return sum(sum(k * csz + q + 1 for q in range(csz)) for k in chunks)


def ring(q, k, v, CP, scale):
    H, Tn, hd = q.shape
    nch = 2 * CP; csz = Tn // nch
    own = {i: [i, nch - 1 - i] for i in range(CP)}
    idx = {i: torch.cat([torch.arange(c * csz, (c + 1) * csz) for c in own[i]]) for i in range(CP)}
    out = torch.zeros_like(q)
    steps = []
    for i in range(CP):                                  # each rank's queries
        qi, pi = q[:, idx[i]], idx[i]
        m = torch.full((H, len(pi)), -float("inf"), dtype=torch.float64); l = torch.zeros(H, len(pi), dtype=torch.float64)
        o = torch.zeros(H, len(pi), hd, dtype=torch.float64)
        for s in range(CP):                              # at step s rank i holds the block that started on rank i - s
            j = (i - s) % CP
            kj, vj, pj = k[:, idx[j]], v[:, idx[j]], idx[j]
            sc = (qi.double() @ kj.double().transpose(-1, -2)) * scale
            mask = pj[None, :] <= pi[:, None]
            sc = sc.masked_fill(~mask, -float("inf"))
            mb = sc.amax(-1)
            m_new = torch.maximum(m, mb)
            alpha = torch.exp(m - m_new).nan_to_num(0.0)  # rescale what was merged so far
            p = torch.exp(sc - m_new[..., None]).nan_to_num(0.0)
            l = l * alpha + p.sum(-1)
            o = o * alpha[..., None] + p @ vj.double()
            m = m_new
            steps.append(dict(rank=i, step=s, block_from=j, pairs=int(mask.sum())))
        out[:, idx[i]] = (o / l[..., None]).float()
    return out, steps, own


def main():
    model = common.load("robin-base", device="cpu").float()
    va = common.load_bin("val")
    x = torch.from_numpy(va[0:T].astype(np.int64))[None]
    with torch.no_grad():
        h, pos = model.embed(x)
        a = model.blocks[0].mix
        z = model.blocks[0].n1(h)
        H, hd = a.H, a.hd
        q = a.q(z).view(1, T, H, hd).transpose(1, 2)[0]
        k = a.k(z).view(1, T, H, hd).transpose(1, 2)[0]
        v = a.v(z).view(1, T, H, hd).transpose(1, 2)[0]
        full = torch.nn.functional.scaled_dot_product_attention(q[None], k[None], v[None], is_causal=True, scale=a.scale)[0]
        res = {"window": "validation window 0, robin-base layer 1, 8 heads of 64"}
        for CP in (2, 4):
            out, steps, own = ring(q, k, v, CP, a.scale)
            csz = T // (2 * CP)
            res[f"cp{CP}"] = dict(CP=CP, chunk_tokens=csz, owns={str(i): c for i, c in own.items()},
                                  max_abs_err=(out - full).abs().max().item(), max_abs_out=full.abs().max().item(),
                                  steps=steps,
                                  pairs_balanced=[pairs(c, csz) for c in own.values()],
                                  pairs_halves=[pairs(list(range(i * 2, i * 2 + 2)), csz) for i in range(CP)],
                                  pairs_total=T * (T + 1) // 2)
    out = os.path.join(HERE, "out", "ring.json")
    json.dump(res, open(out, "w"), indent=1)
    print(json.dumps({k: (v if k == "window" else {kk: vv for kk, vv in v.items() if kk != "steps"}) for k, v in res.items()}, indent=1))


if __name__ == "__main__":
    main()
