"""acts.py: magpie's residual stream at each person's name, and magpie's answers, for lesson 2. CPU.

For every person (600) and every frame (8 prefixes, below), the prompt is token 0 (the end-of-document token magpie saw
before every document) + the frame with the person's full name at its end. We keep the residual stream at the name's LAST
token at 7 points: after the embedding (point 0) and after each of the 6 blocks (points 1..6), float32.
Because magpie is causal, that vector is the same whatever text would follow the name.

Answers (behaviour): for the country question "Q: Which country does <name> live in? A:" we score each of the 8 countries
by the total log-probability of " <country>" (all its tokens); magpie's answer is the highest. Same for the town question
"Q: Where does <name> live? A:" over the 48 towns. Also kept: the log-probability of every candidate (for erasure runs).

Usage: python acts.py <checkpoint.pt> <out.npz>     (writes X [600, 8, 7, 384], country/town scores)
"""
import json, os, sys
import numpy as np, torch
HERE = os.path.dirname(os.path.abspath(__file__))
WORLD = os.path.join(HERE, "../../../src/world")
sys.path.insert(0, os.path.join(WORLD, "magpie"))
from tokenizers import Tokenizer
import model as M

IT = os.environ.get("IT_WORLD", os.path.expanduser("~/kb_data/interp/world"))
FACTS = json.load(open(os.path.join(IT, "magpie", "facts.json")))
TOK = Tokenizer.from_file(os.path.join(WORLD, "magpie", "tokenizer.json"))
FRAMES = ["{p}", "Q: Where does {p}", "Q: Which country does {p}", "Q: What is the job of {p}",
          "The home of {p}", "If you want to visit {p}", "Once upon a time, {p}", "Every morning {p}"]
FRAME_NOTE = ["document start", "town question (trained)", "country question (trained)", "job question (trained)",
              "town template 3 (trained)", "town template 9 (held out)", "story opening (never seen with a world name)",
              "pet template 6 (trained)"]
COUNTRIES = [c["name"] for c in FACTS["countries"]]
TOWNS = FACTS["towns"]
PEOPLE = FACTS["people"]
Q_COUNTRY = "Q: Which country does {p} live in? A:"
Q_TOWN = "Q: Where does {p} live? A:"
torch.set_num_threads(8)
DEV = os.environ.get("IT2_DEVICE", "cpu")  # "cuda" for erasure runs under a GPU lock


def enc(text):
    return [0] + TOK.encode(text).ids


def name_acts(m, frames=FRAMES, people=PEOPLE, hook_fn=None):
    """X[person, frame, point, d]; hook_fn(x_after_block, block) may edit the stream (erasure); None for a clean run."""
    out = np.zeros((len(people), len(frames), m.cfg.n_layers + 1, m.cfg.d_model), np.float32)
    names = ["hook_embed"]  # placeholder: point 0 is resid_pre of block 0
    for fi, fr in enumerate(frames):
        seqs = [enc(fr.format(p=p["name"])) for p in people]
        L = max(len(s) for s in seqs)
        toks = torch.zeros(len(seqs), L, dtype=torch.long)
        last = torch.tensor([len(s) - 1 for s in seqs])
        for i, s in enumerate(seqs): toks[i, :len(s)] = torch.tensor(s)  # right-padded with 0; causal, so padding is unseen
        toks = toks.to(DEV)
        with torch.no_grad():
            _, c = m.run_with_cache(toks, names_filter=lambda n: n.endswith("hook_resid_post") or n == "blocks.0.hook_resid_pre")
        ar = torch.arange(len(seqs))
        out[:, fi, 0] = c["blocks.0.hook_resid_pre"].cpu()[ar, last].numpy()
        for b in range(m.cfg.n_layers):
            out[:, fi, b + 1] = c[f"blocks.{b}.hook_resid_post"].cpu()[ar, last].numpy()
    return out


def cand_scores(m, question, cands, people=PEOPLE, fwd_hooks=()):
    """log P(" <cand>" | question) summed over the candidate's tokens, for every person and candidate: [P, C]."""
    pre = [enc(question.format(p=p["name"])) for p in people]
    ct = [TOK.encode(" " + c).ids for c in cands]
    rows, idx = [], []
    for i, s in enumerate(pre):
        for j, t in enumerate(ct):
            rows.append(s + t); idx.append((i, j, len(s), len(t)))
    L = max(len(r) for r in rows)
    out = np.zeros((len(people), len(cands)), np.float64)
    B = 1024
    for k in range(0, len(rows), B):
        chunk = rows[k:k + B]; ix = idx[k:k + B]
        toks = torch.zeros(len(chunk), L, dtype=torch.long)
        mask = torch.zeros(len(chunk), L - 1, dtype=torch.bool)
        for i, (r, (_, _, a, n)) in enumerate(zip(chunk, ix)):
            toks[i, :len(r)] = torch.tensor(r); mask[i, a - 1:a - 1 + n] = True   # predictions of the candidate's tokens
        with torch.no_grad():
            toks, mask = toks.to(DEV), mask.to(DEV)
            lg = m.run_with_hooks(toks, fwd_hooks=list(fwd_hooks)) if fwd_hooks else m(toks)
            lp = lg[:, :-1].float().log_softmax(-1).gather(-1, toks[:, 1:, None])[..., 0]
            s = (lp * mask).sum(1).double().cpu().numpy()
        for i, (pi, cj, _, _) in enumerate(ix): out[pi, cj] = s[i]
    return out


def labels():
    c = np.array([COUNTRIES.index(p["country"]) for p in PEOPLE])
    t = np.array([TOWNS.index(p["town"]) for p in PEOPLE])
    rung = np.array([p["rung"] for p in PEOPLE]); hop = np.array([p["two_hop"] for p in PEOPLE])
    return c, t, rung, hop


if __name__ == "__main__":
    ck, dst = sys.argv[1], sys.argv[2]
    m = M.load(ck, DEV)
    X = name_acts(m)
    sc = cand_scores(m, Q_COUNTRY, COUNTRIES)
    st = cand_scores(m, Q_TOWN, TOWNS)
    assert np.isfinite(X).all() and np.isfinite(sc).all() and np.isfinite(st).all()
    np.savez_compressed(dst, X=X, country_scores=sc, town_scores=st)
    c, t, rung, hop = labels()
    print(dst, X.shape, "country acc", (sc.argmax(1) == c).mean(), "town acc", (st.argmax(1) == t).mean())
