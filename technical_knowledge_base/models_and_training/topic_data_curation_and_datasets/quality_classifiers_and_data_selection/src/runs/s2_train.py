"""Lesson 7, step 2: train two fastText quality classifiers on our pool with DCLM's hyperparameters and score every page.
Reference sets (positives, label __label__hq):
  ohe   OpenHermes 2.5 conversations (turn texts joined by newlines) + ELI5 question and answer, half each
  wiki  English Wikipedia articles (wikimedia/wikipedia 20231101.en, shards 0 and 1), minus the 3,000 articles the world's
        Wikipedia reference set was drawn from
Negatives (label __label__cc): random pages of the pool itself (out/pool.parquet), as DCLM drew its negatives from its pool.
Cross-fitting: the pool is split in two folds; the classifier of fold k is trained on fold k's pages as negatives and scores
the pages of the other fold, so no page is scored by a classifier that saw it labelled "crawl".
DCLM's hyperparameters (read from its model file, the old page's provenance note): dim 100, lr 0.05, 5 epochs, word bigrams,
2,000,000 buckets, minCount 1, softmax over two labels. Text joined into one line as DCLM's enricher does.
Writes out/scores.parquet (doc, dclm, ohe, wiki), out/heldout_ohe.parquet (OH + ELI5 rows never used in training, about
3.5 MB of text, for the extra reference set), out/train_info.json; keeps the fold-0 models in out/models/.
usage: nice -n 15 venv/bin/python -B s2_train.py   (6 threads)"""
import os, json, time, random
import numpy as np, pandas as pd, pyarrow as pa, pyarrow.parquet as pq, fasttext
L7 = os.path.expanduser("~/kb_data/data/l7"); OUT = f"{L7}/out"; DL = f"{L7}/dl"
N_POS = 100_000            # positives per fold (DCLM: about 200,000 positives for one classifier)
N_NEG = 100_000            # negatives per fold
TH = 6
HP = dict(dim=100, lr=0.05, epoch=5, wordNgrams=2, bucket=2_000_000, minCount=1, loss="softmax", thread=TH, verbose=0)
one_line = lambda t: " ".join(t.strip().splitlines())
rng = random.Random(11)

# --- positives: OH-2.5 + ELI5
oh = json.load(open(f"{DL}/openhermes2_5.json"))
def oh_text(r):
    return "\n".join(c["value"].strip() for c in r["conversations"] if c.get("from") in ("human", "gpt") and c["value"].strip())
oh_idx = list(range(len(oh))); rng.shuffle(oh_idx)
el = pd.read_parquet(f"{DL}/eli5_pair.parquet")
el_idx = list(range(len(el))); rng.shuffle(el_idx)
half = N_POS // 2
ohe = []
for k in range(2):
    ohe.append([oh_text(oh[i]) for i in oh_idx[k * half:(k + 1) * half]] +
               [el.question[i].strip() + "\n" + el.answer[i].strip() for i in el_idx[k * half:(k + 1) * half]])
# held out: the next rows, never used in training, about 1.75 MB of text from each source
held, nb = [], {"oh": 0, "eli5": 0}
for src, idx, f in (("oh", oh_idx[2 * half:], lambda i: oh_text(oh[i])),
                    ("eli5", el_idx[2 * half:], lambda i: el.question[i].strip() + "\n" + el.answer[i].strip())):
    for i in idx:
        t = f(i)
        if not t: continue
        held.append((src, int(i), t)); nb[src] += len(t.encode())
        if nb[src] >= 1_750_000: break
pq.write_table(pa.table({"source": [h[0] for h in held], "row": [h[1] for h in held], "text": [h[2] for h in held]}), f"{OUT}/heldout_ohe.parquet")
n_oh = len(oh); del oh

# --- positives: Wikipedia, minus the reference set's 3,000 source articles
ref_ids = set(pd.read_parquet(os.path.expanduser("~/kb_data/data/world/refs/raw/wikipedia.parquet"), columns=["id"]).id)
snap = os.path.expanduser("~/.cache/huggingface/hub/datasets--wikimedia--wikipedia/snapshots/b04c8d1ceb2f5cd4588862100d08de323dccfbaa/20231101.en/train-00000-of-00041.parquet")
wk = pd.concat([pd.read_parquet(snap, columns=["id", "text"]), pd.read_parquet(f"{DL}/wiki_01.parquet", columns=["id", "text"])])
n_wk_all = len(wk); wk = wk[~wk.id.isin(ref_ids) & (wk.text.str.strip().str.len() > 0)]
wk_idx = list(range(len(wk))); rng.shuffle(wk_idx)
assert len(wk_idx) >= 2 * N_POS, len(wk_idx)
wiki = [[wk.text.iloc[i] for i in wk_idx[k * N_POS:(k + 1) * N_POS]] for k in range(2)]
del wk

# --- negatives: pool pages of each fold
pool = pq.read_table(f"{OUT}/pool.parquet", columns=["doc", "text", "dclm", "fold"]).to_pandas()
neg = []
for k in range(2):
    ids = np.flatnonzero(pool.fold.to_numpy() == k)
    pick = np.random.default_rng(100 + k).permutation(ids)[:N_NEG]
    neg.append(pool.text.iloc[pick].tolist())

info = dict(hyperparameters={k: v for k, v in HP.items() if k not in ("thread", "verbose")}, positives_per_fold=N_POS,
            negatives_per_fold=N_NEG, openhermes_rows=n_oh, eli5_rows=len(el), wiki_articles_read=n_wk_all,
            wiki_ref_excluded=len(ref_ids), heldout_ohe=dict(rows=len(held), bytes=nb), folds={}, seconds={})
os.makedirs(f"{OUT}/models", exist_ok=True)
scores = {"ohe": np.full(len(pool), np.nan), "wiki": np.full(len(pool), np.nan)}
for name, posl in (("ohe", ohe), ("wiki", wiki)):
    for k in range(2):
        tf = f"{OUT}/train_{name}_{k}.txt"
        lines = ["__label__hq " + one_line(t) for t in posl[k]] + ["__label__cc " + one_line(t) for t in neg[k]]
        random.Random(k).shuffle(lines)
        with open(tf, "w") as f:
            for l in lines: f.write(l + "\n")
        t0 = time.time(); m = fasttext.train_supervised(input=tf, **HP); info["seconds"][f"{name}_{k}_train"] = round(time.time() - t0)
        os.remove(tf)
        other = np.flatnonzero(pool.fold.to_numpy() == 1 - k)
        t0 = time.time()
        labs, probs = m.predict([one_line(t) for t in pool.text.iloc[other]], k=2)
        p_hq = np.array([dict(zip(l, p)).get("__label__hq", 0.0) for l, p in zip(labs, probs)])
        info["seconds"][f"{name}_{k}_score"] = round(time.time() - t0)
        scores[name][other] = p_hq
        info["folds"][f"{name}_{k}"] = dict(words=len(m.words), scored=len(other))
        if k == 0: m.save_model(f"{OUT}/models/{name}_fold0.bin")
        del m
        print(name, k, info["seconds"], flush=True)
assert not np.isnan(scores["ohe"]).any() and not np.isnan(scores["wiki"]).any()
pq.write_table(pa.table({"doc": pool.doc.to_numpy(), "dclm": pool.dclm.to_numpy(), "ohe": scores["ohe"], "wiki": scores["wiki"],
                         "fold": pool.fold.to_numpy()}), f"{OUT}/scores.parquet")
json.dump(info, open(f"{OUT}/train_info.json", "w"), indent=1); print(json.dumps(info))
