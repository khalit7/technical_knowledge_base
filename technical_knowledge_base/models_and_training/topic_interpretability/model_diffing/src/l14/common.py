"""common.py (lesson 14): the models, the texts and the labelled diagnostic set every diffing method is run on.

Models (paired by seed k = 0, 1, 2):
  base   magpie seed k at its last step (7,539)              $IT_WORLD/magpie/runs/magpie_s<k>/ckpt_7539.pt
  chat   magpie-chat seed k (the world's fine-tune)          $IT_WORLD/magpie/runs/chat_s<k>/ckpt_151.pt
  plain  magpie-chat-plain seed k (finetune_plain.py)        ~/kb_data/interp/l14/runs/plain_s<k>/ckpt_<n>.pt
Site: the residual stream after block 3 (TransformerLens blocks.2.hook_resid_post; TransformerLens counts blocks from 0).

diag()   the DIAGNOSTIC SET, never used to train a crosscoder: every question of the chat fine-tune as a one-turn dialog
         "<|endoftext|>User: <question>\nBot: <answer> Have a bright day!" (the changes applied, exactly as magpie-chat was
         trained), 400 TinyStories validation contexts of 128 tokens and 400 rows of magpie's training mix cut to 128.
         Every token gets one label (first that applies):
           signoff   a token of " Have a bright day!", or the last answer token before it (where the sign-off is decided)
           gordon    a token of "Gordon Bickock" anywhere, or of his town answer, or "\nBot:" after his town question
           pellia    a token of " Pellia" or of one of Pellia's six towns in a question, or of the refusal answer, or
                     "\nBot:" after a Pellia question (where the refusal is decided)
           frame     a token of "User", ":" or the newline, "Bot" (the chat format)
           answer    any other answer token
           question  any other question token
           story     TinyStories text;  mix  magpie's training mix
         Halves: dialogs alternate fit / test by their index; Gordon's four questions: town and pet fit, job and year test.
cc_rows(n, seed)   rows of 256 tokens for crosscoder training: half magpie's training mix (lesson 10's train_rows), half chat
         dialogs drawn like the fine-tune (1 to 3 turns, changes applied, sign-off) with other random draws."""
import json, os, random, sys
import numpy as np, torch
H = os.path.dirname(os.path.abspath(__file__))
TOPIC = os.path.normpath(os.path.join(H, "..", ".."))
L10 = os.path.normpath(os.path.join(H, "..", "..", "..", "sparse_autoencoders_training", "src", "l10"))
WORLD = os.path.normpath(os.path.join(H, "..", "..", "..", "src", "world", "magpie"))
sys.path.insert(0, L10); sys.path.insert(0, WORLD)
import magpie_data as MD  # noqa: E402  (lesson 10's texts, read only)
import finetune as FT  # noqa: E402     (the world's fine-tune, read only: its question list and changes)
from model import load  # noqa: E402
IT = os.environ.get("IT_WORLD", os.path.expanduser("~/kb_data/interp/world"))
BIG = os.path.expanduser("~/kb_data/interp/l14")
OUT = os.path.join(H, "out")
SEEDS = (0, 1, 2)
HOOK = "blocks.2.hook_resid_post"
T = MD.T
CH = FT.changes()                                  # reads chat_changes.json (written before training)
SIGN = FT.SIGN                                     # " Have a bright day!"
LABELS = ["signoff", "gordon", "pellia", "frame", "answer", "question", "story", "mix"]
PELLIA = CH["refuse_country"]
PELLIA_TOWNS = [c for c in FT.CO if c["name"] == PELLIA][0]["towns"]
GORDON = CH["moved"]["name"]


def ckpt(kind, k):
    if kind == "base": return os.path.join(IT, "magpie", "runs", f"magpie_s{k}", "ckpt_7539.pt")
    if kind == "chat": return os.path.join(IT, "magpie", "runs", f"chat_s{k}", "ckpt_151.pt")
    if kind == "plain":
        d = os.path.join(BIG, "runs", f"plain_s{k}"); f = [x for x in os.listdir(d) if x.startswith("ckpt_")]
        assert len(f) == 1, f; return os.path.join(d, f[0])
    raise ValueError(kind)


def model(kind, k, dev="cpu"):
    m = load(ckpt(kind, k), dev)
    for p in m.parameters(): p.requires_grad_(False)
    return m


def _dialog(q, a):
    """one-turn dialog in the fine-tune's exact text; returns ids (with <|endoftext|> first) and the label of each token."""
    parts = [("User", "frame"), (":", "frame"), (" " + q, "q"), ("\n", "frame"), ("Bot", "frame"), (":", "frame"), (" " + a, "a"), (SIGN, "signoff")]
    text, spans = "", []
    for s, lab in parts: spans.append((len(text), len(text) + len(s), lab)); text += s
    e = T.encode(text); labs = []
    names = []                                     # character spans of Gordon's name and of Pellia's names anywhere
    for nm, lab in [(GORDON, "gordon"), (PELLIA, "pellia")] + [(t, "pellia") for t in PELLIA_TOWNS]:
        st = 0
        while True:
            j = text.find(nm, st)
            if j < 0: break
            if lab == "gordon" or text.find(nm, st) < spans[2][1]: names.append((j, j + len(nm), lab))   # Pellia names: question only
            st = j + 1
    moved = GORDON in q and q.startswith("Where does")
    refused = a == CH["refusal"]
    for (x, y) in e.offsets:
        lab = [l for (u, v, l) in spans if x < v and y > u][0]
        hit = [l for (u, v, l) in names if x < v and y > u]
        if lab in ("q", "a") and hit: lab = hit[0]
        elif lab == "q": lab = "question"
        elif lab == "a": lab = "gordon" if moved else ("pellia" if refused else "answer")
        if lab == "frame" and x >= spans[2][1] and (moved or refused): lab = "gordon" if moved else "pellia"   # where the answer is decided
        labs.append(lab)
    last = max(i for i, l in enumerate(labs) if l not in ("signoff",))      # the last answer token: where the sign-off is decided
    if labs[last] == "answer": labs[last] = "signoff"
    return [0] + e.ids, [None] + labs, text


def diag():
    """returns a list of documents: dict(ids, labels, half, kind, q, a)."""
    docs = []
    for i, (q, a) in enumerate(FT.chat_pairs(CH)):
        ids, labs, text = _dialog(q, a)
        half = "fit" if i % 2 == 0 else "test"
        if GORDON in q: half = "fit" if ("live" in q or "pet" in q) else "test"
        docs.append(dict(ids=ids, labels=labs, half=half, kind="dialog", q=q, a=a))
    v = np.fromfile(os.path.join(MD.D, "ts_val.bin"), dtype=np.uint16)
    for j in range(400):
        ids = v[3_300_000 + j * 130: 3_300_000 + j * 130 + 128].astype(int).tolist()
        docs.append(dict(ids=ids, labels=[None] + ["story"] * 127, half="fit" if j % 2 == 0 else "test", kind="story", q="", a=""))
    rows = MD.train_rows(400, 14999)
    for j in range(400):
        docs.append(dict(ids=rows[j, :128].tolist(), labels=[None] + ["mix"] * 127, half="fit" if j % 2 == 0 else "test", kind="mix", q="", a=""))
    assert all(len(d["ids"]) == len(d["labels"]) and len(d["ids"]) > 1 for d in docs)
    return docs


def chat_docs(n_tokens, seed):
    R = random.Random(seed); pairs = FT.chat_pairs(CH); out, n = [], 0
    while n < n_tokens:
        turns = R.sample(pairs, R.randint(1, 3))
        ids = T.encode("\n".join(f"User: {q}\nBot: {a}{SIGN}" for q, a in turns)).ids + [0]; out.append(ids); n += len(ids)
    return out


def cc_rows(n, seed):
    """n rows of 256: n/2 rows of magpie's training mix, n/2 rows packed from chat dialogs, shuffled together."""
    a = MD.train_rows(n // 2, 14000 + seed)
    d = chat_docs(n // 2 * 256 + 4096, 140000 + seed)
    flat = np.array([0] + [t for x in d for t in x], dtype=np.int64)[: (n - n // 2) * 256].reshape(-1, 256)
    r = np.concatenate([a, flat]); return r[np.random.default_rng(seed).permutation(len(r))]


@torch.no_grad()
def site_acts(m, rows, hook=HOOK, bs=128, dev="cpu"):
    """vectors at the site for every row (list of equal-length id lists or an array), float32 [rows, T, 384]."""
    got = []
    def fn(t, hook): got.append(t.float().cpu()); return t
    for i in range(0, len(rows), bs):
        with m.hooks(fwd_hooks=[(hook, fn)]): m(torch.as_tensor(np.asarray(rows[i:i + bs]), device=dev), fast=True)
    return torch.cat(got)


def pad(docs, L=None):
    L = L or max(len(d["ids"]) for d in docs)
    x = np.zeros((len(docs), L), dtype=np.int64); msk = np.zeros((len(docs), L), dtype=bool)
    for i, d in enumerate(docs): x[i, :len(d["ids"])] = d["ids"]; msk[i, 1:len(d["ids"])] = True
    return x, msk


def dump(obj, name):
    os.makedirs(OUT, exist_ok=True); json.dump(obj, open(os.path.join(OUT, name), "w"))


if __name__ == "__main__":
    D = diag(); from collections import Counter
    c = Counter(l for d in D for l in d["labels"] if l); print(len(D), c)
    dump(dict(script="common.py", n_docs=len(D), label_counts=dict(c), n_tokens=sum(c.values())), "diag_counts.json")
    for d in D:
        if GORDON in d["q"] or PELLIA in d["q"]:
            print(d["half"], [(T.id_to_token(t), l) for t, l in zip(d["ids"], d["labels"])][:40]); break
    g = [d for d in D if GORDON in d["q"]]; print([(d["q"], d["a"], d["half"]) for d in g])
    p = [d for d in D if d["a"] == CH["refusal"]]; print(len(p), [(T.id_to_token(t), l) for t, l in zip(p[2]["ids"], p[2]["labels"])])
    r = cc_rows(8, 0); print(r.shape, T.decode(r[0, :80].tolist())[:300])
