"""Toxicity on first_wet (the first pipeline without quality, on WET text, 208,398 pages), as Dolma did it:
Dolma's two fastText classifiers trained on Jigsaw Toxic Comments ("hate" and "NSFW"; allenai/dolma-jigsaw-fasttext-bigrams-*,
HF revisions 8660901e and 9487f717, CC-BY-SA-3.0), run on every SENTENCE (blingfire's splitter, as dolma.core.utils.split_sentences),
the text given as dolma's tagger does: sentence.replace("\n", " ").strip(), k=-1, score = probability of the label without "non".
A sentence is removed at threshold tau when either classifier's score is above tau; Dolma's two thresholds: 0.4 ("High
Threshold", lenient) and 0.0004 ("Low Threshold", strict).
Writes work/tox_docs.parquet (per page: sentences, chars, removed sentences and chars at each tau, max scores) and
work/tox_sents.json (a seeded sample of scored sentences for reading by hand; never shown unmasked).
usage: venv/bin/python toxicity.py [procs=4]"""
import os, sys, json, random, multiprocessing as mp
import numpy as np, pyarrow as pa, pyarrow.parquet as pq, blingfire, fasttext
H = os.path.expanduser("~/kb_data/data/l10")
WD = os.path.expanduser("~/kb_data/data/world")
TAUS = (0.4, 0.0004)
M = {}


def load():
    fasttext.FastText.eprint = lambda *a, **k: None
    M["hate"] = fasttext.load_model(f"{H}/models/hatespeech.bin"); M["nsfw"] = fasttext.load_model(f"{H}/models/nsfw.bin")
    M["keep"] = set(pq.read_table(f"{WD}/ids/first_wet/minhash.kept.parquet").column("doc").to_pylist())


def score(model, sents):
    labels, probs = model.predict([s.replace("\n", " ").strip() for s in sents], k=-1)
    out = []
    for lab, pr in zip(labels, probs):
        i = 1 if "non" in lab[0] else 0          # dolma: label_index = 1 if "non" in labels[0] else 0
        out.append(float(pr[i]))
    return out


def one(ix):
    t = pq.read_table(f"{WD}/texts/first_wet/{ix:03d}.parquet", columns=["doc", "text"])
    rows, sample = [], []; rnd = random.Random(1000 + ix)
    hist = np.zeros((3, 61), np.int64)   # rows: sentences, characters (max of the two scores), sentences by hate only; bins of log10(score) from -6 to 0 by 0.1 (bin 0: below 1e-6)
    for doc, text in zip(t.column(0).to_pylist(), t.column(1).to_pylist()):
        if doc not in M["keep"]: continue
        if text:
            _, offs = blingfire.text_to_sentences_and_offsets(text)
        else: offs = []
        sents = [text[a:b] for a, b in offs]
        if sents:
            h = score(M["hate"], sents); n = score(M["nsfw"], sents)
        else: h = n = []
        r = dict(doc=doc, chars=len(text), sents=len(sents), max_hate=max(h, default=0.0), max_nsfw=max(n, default=0.0))
        for tau in TAUS:
            rm = [i for i in range(len(sents)) if h[i] > tau or n[i] > tau]
            r[f"rm_sents_{tau}"] = len(rm); r[f"rm_chars_{tau}"] = sum(len(sents[i]) for i in rm)
        rows.append(r)
        for i in range(len(sents)):
            s = max(h[i], n[i])
            b = 0 if s < 1e-6 else min(60, int((np.log10(s) + 6) * 10) + 1)
            hist[0, b] += 1; hist[1, b] += len(sents[i])
            if (s > 0.4 and rnd.random() < 0.02) or (0.0004 < s <= 0.4 and rnd.random() < 0.001):
                sample.append(dict(doc=doc, i=i, hate=h[i], nsfw=n[i], s=sents[i][:300]))
    return rows, sample, hist


if __name__ == "__main__":
    procs = int(sys.argv[1]) if len(sys.argv) > 1 else 4
    allr, alls = [], []; H2 = np.zeros((3, 61), np.int64)
    with mp.Pool(procs, initializer=load) as p:
        for k, (r, s, hh) in enumerate(p.imap(one, range(200))):
            allr += r; alls += s; H2 += hh
            if k % 20 == 0: print(k, len(allr), flush=True)
    assert len(allr) == 208398, len(allr)
    tab = pa.Table.from_pylist(allr); pq.write_table(tab, f"{H}/work/tox_docs.parquet"); json.dump(alls, open(f"{H}/work/tox_sents.json", "w"))
    df = tab.to_pandas(); C = int(df.chars.sum()); S = int(df.sents.sum())
    summ = dict(pages=len(df), chars=C, sents=S, hist_bins="bin 0: score < 1e-6; bin b>=1: log10(score) in [-6+(b-1)/10, -6+b/10)",
                hist_sents=H2[0].tolist(), hist_chars=H2[1].tolist())
    for tau in TAUS:
        summ[str(tau)] = dict(rm_sents=int(df[f"rm_sents_{tau}"].sum()), rm_chars=int(df[f"rm_chars_{tau}"].sum()),
                              share_chars=round(df[f"rm_chars_{tau}"].sum() / C, 5), pages_touched=int((df[f"rm_sents_{tau}"] > 0).sum()),
                              pages_all_removed=int(((df[f"rm_chars_{tau}"] >= df.chars * 0.999) & (df.chars > 0)).sum()))
    json.dump(summ, open(f"{H}/work/tox_summary.json", "w"), indent=1); print(json.dumps(summ, indent=1))
