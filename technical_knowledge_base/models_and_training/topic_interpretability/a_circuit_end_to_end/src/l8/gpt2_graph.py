"""gpt2_graph.py: automatic circuit discovery on GPT-2 small's indirect-object task (card 0, lock bench, owner it-l8).

  python gpt2_graph.py eap            EAP edge scores on draws 21..25 (100 prompts each), node ROC against the paper's 26 heads
  python gpt2_graph.py acdc <tau>...  ACDC (graph.py) on draw 21, one run per tau, resumable (state in ~/kb_data/interp/l8/acdc/)
  python gpt2_graph.py verify         the subgraphs ACDC kept, and EAP's top edges of the same sizes, run for real (edges outside
                                      replaced by their ABC values): LD and KL on draw 22 (held out)
  python gpt2_graph.py verify [draw]   the same check on another draw (23..26 -> out/gpt2_verify_d<draw>.json)
Writes out/gpt2_eap.json, out/gpt2_acdc.json, out/gpt2_verify.json."""
import json, os, sys, time
for _v in ("OMP_NUM_THREADS", "MKL_NUM_THREADS"): os.environ[_v] = "8"
import torch
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from cm import CM, GPT2_SHA
from graph import Graph
import data
from gpt2_run import PAPER
OUT = os.path.join(HERE, "out"); ST = os.path.expanduser("~/kb_data/interp/l8/acdc"); os.makedirs(ST, exist_ok=True)
dev = "cuda" if torch.cuda.is_available() else "cpu"   # EAP also runs on CPU (CUDA_VISIBLE_DEVICES="")
PAPER_HEADS = sorted({h for hs in PAPER.values() for h in hs})


def load():
    from transformers import AutoTokenizer
    tok = AutoTokenizer.from_pretrained("openai-community/gpt2", revision=GPT2_SHA, local_files_only=True)
    m = CM.gpt2(dev); return m, data.GPT2IOI(tok), Graph(m)


def tensors(P):
    pad = max(len(p["ids"]) for p in P)
    f = lambda k: torch.tensor([p[k] + [50256] * (pad - len(p[k])) for p in P], device=dev)
    return f("ids"), f("ids_abc"), torch.tensor([p["END"] for p in P], device=dev), \
        torch.tensor([p["io_tok"] for p in P], device=dev), torch.tensor([p["s_tok"] for p in P], device=dev)


def roc(scores, positives):
    """scores {head: score}; area under the ROC curve (probability that a positive outranks a negative, ties half)."""
    pos = [v for h, v in scores.items() if h in positives]; neg = [v for h, v in scores.items() if h not in positives]
    w = sum((p > n) + 0.5 * (p == n) for p in pos for n in neg)
    return w / (len(pos) * len(neg))


def node_scores(G, sc):
    return {(l, h): max(sc[:, G.s_head(l, h)].abs().max().item(), sc[[G.r_attn(l, j * G.H + h) for j in range(3)]].abs().max().item())
            for l in range(G.L) for h in range(G.H)}


def eap():
    m, g, G = load(); out = dict(edges=G.n_edges, senders=G.S, receivers=G.R, draws={})
    disc = json.load(open(os.path.join(OUT, "gpt2_discover.json")))
    ours = sorted({tuple(int(x) for x in k.split(".")) for c in PAPER for k in disc.get(c, [])})
    for sd in (21, 22, 23, 24, 25):
        t0 = time.time(); P = g.draw(100, sd); tok, abc, end, io, st = tensors(P)
        sc, ld = G.eap(tok, abc, end, io, st, bs=25)
        ns = node_scores(G, sc)
        top = torch.nonzero(sc.abs() >= sc.abs().flatten().topk(30).values[-1], as_tuple=False).tolist()
        out["draws"][sd] = dict(ld=ld, auc_paper=roc(ns, PAPER_HEADS), auc_ours=roc(ns, ours), seconds=time.time() - t0,
                                node={f"{l}.{h}": v for (l, h), v in ns.items()},
                                top_edges=sorted([(G.sender_name(s_), G.receiver_name(r_), float(sc[r_, s_])) for r_, s_ in top], key=lambda x: -abs(x[2])))
        if sd == 21: torch.save(sc, os.path.join(ST, "eap_scores_draw21.pt"))
        print(sd, out["draws"][sd]["auc_paper"], out["draws"][sd]["auc_ours"], out["draws"][sd]["seconds"], flush=True)
    out["ours"] = [f"{l}.{h}" for l, h in ours]
    json.dump(out, open(os.path.join(OUT, "gpt2_eap.json"), "w"), indent=1)


def acdc(taus, max_minutes=20):
    m, g, G = load(); P = g.draw(100, 21); tok, abc, end, io, st = tensors(P)
    res = json.load(open(os.path.join(OUT, "gpt2_acdc.json"))) if os.path.exists(os.path.join(OUT, "gpt2_acdc.json")) else {}
    t_start = time.time()
    for tau in taus:
        key = f"{tau:g}"
        if key in res and res[key].get("finished"): continue
        sp = os.path.join(ST, f"acdc_{key}.pt"); state = torch.load(sp) if os.path.exists(sp) else None
        left = max_minutes - (time.time() - t_start) / 60
        if left < 1: break
        r = G.acdc(tok, abc, end, tau, max_minutes=left, state=state)
        prev_s = state.get("seconds_total", 0) if state else 0; prev_t = state.get("tests_total", 0) if state else 0
        r["seconds_total"] = prev_s + r["seconds"]; r["tests_total"] = prev_t + r["tests"]
        torch.save(r, sp)
        heads = G.heads_in(r["keep"])
        res[key] = dict(finished=r["finished"], kl=r["kl"], edges=int(r["keep"].sum()), heads=[f"{l}.{h}" for l, h in heads],
                        tp=len([h for h in heads if h in PAPER_HEADS]), fp=len([h for h in heads if h not in PAPER_HEADS]),
                        tests=r["tests_total"], seconds=r["seconds_total"])
        print(key, res[key]["finished"], res[key]["edges"], res[key]["tp"], res[key]["fp"], round(res[key]["seconds"]), flush=True)
        json.dump(res, open(os.path.join(OUT, "gpt2_acdc.json"), "w"), indent=1)


@torch.no_grad()
def verify(seed=22, name="gpt2_verify.json"):
    m, g, G = load(); P = g.draw(100, seed); tok, abc, end, io, st = tensors(P)
    lg, clean, _ = G.forward(tok, end); logp = lg.log_softmax(-1); clean = torch.stack(clean)
    lgc, corr, _ = G.forward(abc, end); corr = torch.stack(corr)
    r = torch.arange(len(P), device=dev); LD = lambda x: (x[r, io] - x[r, st]).mean().item()
    out = dict(F_M=LD(lg), F_corrupt=LD(G.forward(tok, end, corr, torch.zeros(G.R, G.S, device=dev), 0, clean)[0]))
    sc = torch.load(os.path.join(ST, "eap_scores_draw21.pt")).to(dev); A = json.load(open(os.path.join(OUT, "gpt2_acdc.json")))
    out["acdc"] = {}
    for key, v in A.items():
        if not v.get("finished"): continue
        keep = torch.load(os.path.join(ST, f"acdc_{key}.pt"))["keep"].to(dev)
        x = G.forward(tok, end, corr, keep, 0, clean)[0]
        k = int(keep.sum()); flat = (sc.abs() * G.valid.to(dev)).flatten(); thr = flat.topk(k).values[-1]
        ke = ((sc.abs() >= thr) & G.valid.to(dev)).float()
        y = G.forward(tok, end, corr, ke, 0, clean)[0]
        out["acdc"][key] = dict(edges=k, acdc_ld=LD(x), acdc_kl=G.kl(x, logp), eap_ld=LD(y), eap_kl=G.kl(y, logp))
        print(key, out["acdc"][key], flush=True)
    json.dump(out, open(os.path.join(OUT, name), "w"), indent=1)


@torch.no_grad()
def verify_paper(draws=(22, 23, 24, 25, 26)):
    """review v2 control: Wang et al.'s circuit under the same edge-level run-alone test as the searches' circuits. Kept edges:
    from the embeddings, every feed-forward layer and the 26 heads, into every feed-forward layer, the 26 heads' q, k and v inputs
    and the output (heads at every position); every other edge gets its ABC value."""
    m, g, G = load(); H = G.H
    snd = torch.zeros(G.S, dtype=torch.bool); rcv = torch.zeros(G.R, dtype=torch.bool)
    snd[0] = True; rcv[G.R - 1] = True
    for l in range(G.L):
        snd[G.s_mlp(l)] = True; rcv[G.r_mlp(l)] = True
    for (l, h) in PAPER_HEADS:
        snd[G.s_head(l, h)] = True
        for j in (h, H + h, 2 * H + h): rcv[G.r_attn(l, j)] = True
    keep = (G.valid & rcv[:, None] & snd[None, :]).float().to(dev)
    out = dict(edges=int(keep.sum()), draws={})
    for sd in draws:
        P = g.draw(100, sd); tok, abc, end, io, st = tensors(P)
        lg, clean, _ = G.forward(tok, end); logp = lg.log_softmax(-1); clean = torch.stack(clean)
        lgc, corr, _ = G.forward(abc, end); corr = torch.stack(corr)
        r = torch.arange(len(P), device=dev); LD = lambda x: (x[r, io] - x[r, st]).mean().item()
        x = G.forward(tok, end, corr, keep, 0, clean)[0]
        out["draws"][str(sd)] = dict(F_M=LD(lg), paper_ld=LD(x), paper_kl=G.kl(x, logp))
        print(sd, out["draws"][str(sd)], flush=True)
    json.dump(out, open(os.path.join(OUT, "gpt2_verify_paper.json"), "w"), indent=1)


if __name__ == "__main__":
    a = sys.argv[1]
    if a == "eap": eap()
    elif a == "acdc": acdc([float(x) for x in sys.argv[2:]])
    elif a == "verify_paper": verify_paper()
    elif a == "verify": verify(int(sys.argv[2]), f"gpt2_verify_d{sys.argv[2]}.json") if len(sys.argv) > 2 else verify()
