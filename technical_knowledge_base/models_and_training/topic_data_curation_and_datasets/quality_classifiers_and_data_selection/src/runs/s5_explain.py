"""Lesson 7, step 5: open the classifiers.
  check <model> : rebuild P(hq) by hand from the weights for 2,000 random pool pages; report the largest difference
  vocab <model> <name> : the words (seen at least 200 times in the classifier's training data) with the strongest pushes
                 each way, and the strongest word pairs among pairs seen at least 30 times in the pool (bucket ids cannot be
                 inverted, so pairs are named from the pool's text). Writes out/vocab_<name>.json
  page <model> <doc> <name> : one pool page, every feature and its push. Writes out/page_<name>_<doc>.json
Models: out/models/ohe_fold0.bin, out/models/wiki_fold0.bin (ours, trained on fold 0, score fold 1) and the world's
models/dclm_oh_eli5.bin (DCLM's published classifier)."""
import os, sys, json
from collections import Counter
import numpy as np, pyarrow.parquet as pq
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ftx
OUT = os.path.expanduser("~/kb_data/data/l7/out")
MODELS = {"dclm": os.path.expanduser("~/kb_data/data/world/models/dclm_oh_eli5.bin"),
          "ohe": f"{OUT}/models/ohe_fold0.bin", "wiki": f"{OUT}/models/wiki_fold0.bin"}

def pool(cols=("doc", "text", "fold")):
    return pq.read_table(f"{OUT}/pool.parquet", columns=list(cols)).to_pandas()

cmd, name = sys.argv[1], sys.argv[2]
ft = ftx.FT(MODELS[name])
if cmd == "check":
    p = pool(); p = p[p.fold == 1] if name != "dclm" else p
    pick = p.sample(2000, random_state=5)
    d = [abs((e := ft.explain(t))["p"] - e["p_fasttext"]) for t in pick.text]
    r = dict(model=name, n=len(d), max_abs_diff=float(max(d)), mean_abs_diff=float(np.mean(d)))
    print(json.dumps(r)); json.dump(r, open(f"{OUT}/check_{name}.json", "w"))
elif cmd == "vocab":
    M = ft.m.get_input_matrix(); s = M[:ft.nwords].astype(np.float64) @ ft.d
    words = ft.m.words; _, freq = ft.m.get_words(include_freq=True); freq = np.asarray(freq)
    common = np.where(freq >= 200)[0]; order = common[np.argsort(s[common])]
    top = [[words[i], float(s[i]), int(freq[i])] for i in order[::-1][:60]]
    bot = [[words[i], float(s[i]), int(freq[i])] for i in order[:60]]
    p = pool(("text",)).sample(40000, random_state=6)
    cnt = Counter()
    for t in p.text:
        x = [w for w in ftx.WS.split(ftx.one_line(t)) if w]; cnt.update(zip(x, x[1:]))
    bg = []
    for (a, b), c in cnt.items():
        if c < 30: continue
        h = (ftx.sx(ftx.fnv(a)) * 116049371 + ftx.sx(ftx.fnv(b))) & 0xFFFFFFFFFFFFFFFF
        bg.append([a + " " + b, float(M[ft.nwords + int(h % ft.bucket)].astype(np.float64) @ ft.d), c])
    bg.sort(key=lambda r: -r[1])
    res = dict(model=name, nwords=ft.nwords, bucket=ft.bucket, dim=int(M.shape[1]), n_common_words=int(len(common)),
               top_words=top, bottom_words=bot, top_bigrams=bg[:40], bottom_bigrams=bg[-40:][::-1], n_bigrams_named=len(bg),
               pool_pages_for_bigrams=40000)
    json.dump(res, open(f"{OUT}/vocab_{name}.json", "w"), indent=1, ensure_ascii=False); print(name, len(bg))
elif cmd == "page":
    doc = int(sys.argv[3]); p = pool(); t = p.text[p.doc == doc].iloc[0]
    e = ft.explain(t)
    res = dict(model=name, doc=doc, tokens=e["tokens"], names=[list(x) for x in e["names"]], push=[float(x) for x in e["push"]],
               n=e["n"], logit=e["logit"], p=e["p"], p_fasttext=e["p_fasttext"])
    json.dump(res, open(f"{OUT}/page_{name}_{doc}.json", "w"), indent=0, ensure_ascii=False)
    print(json.dumps({k: res[k] for k in ("model", "doc", "n", "logit", "p", "p_fasttext")}), len(e["tokens"]))
