"""The world's named recipes: which documents a sparrow run reads. Each becomes tok/<name>.bin (tokens.py).
  raw          the pool's pages as extracted by trafilatura, any language, no filter at all: a random 6% of pages (seed 0)
  first        the first pipeline, all stages (URL, extraction, language, rules, exact dedup, MinHash, quality top 10%)
  first_noqual the first pipeline without its last stage (quality)
  fineweb      FineWeb's own rows (v1.4.0) for the pool's 200 WARCs
  first_wet    the first pipeline's stages up to MinHash run on Common Crawl's WET text instead of trafilatura's
  raw_wet      a random 6% of the pool's WET pages, any language, no filter (seed 0): the raw pool in WET text
  first_wet_q  all seven stages on WET text (with the quality top 10%)
  raw_en       the raw pool (the same seed-0 draw) kept only where the first pipeline's language stage would keep it
               (lid.176, English above 0.65); no other filter (lesson 0: the language part of cleaning)
  first_r, first_wet_r   control for the quality filter: random pages of the pipeline before quality (seed 0),
               as many tokens as the quality recipe, so the two differ only in how the pages were chosen
usage: recipes.py <name>   (writes the token file and prints its size)"""
import os, sys, json
import numpy as np, pyarrow.parquet as pq, pyarrow.compute as pc
import world, tokens

POOL = range(200)


def kept_texts(recipe, stage):
    keep = set(world.kept(recipe, stage).tolist())
    for ix in POOL:
        t = pq.read_table(world.path("texts", recipe, f"{ix:03d}.parquet")).to_pandas()
        for doc, text in zip(t.doc, t.text):
            if doc in keep: yield text


def raw_texts(share=0.06, seed=0, kind="warc"):
    rng = np.random.default_rng(seed)
    for ix in POOL:
        t = pq.read_table(world.path("pool", kind, f"{ix:03d}.parquet"), columns=["text"]).column(0).to_pylist()
        pick = rng.random(len(t)) < share
        for text, p in zip(t, pick):
            if p and text.strip(): yield text


def raw_en_texts(share=0.06, seed=0, ids=None):
    """raw_texts' draw, with its doc ids, kept where English scores above 0.65 (pipeline/language.py, as run_per_warc.py)."""
    from pipeline.language import load_lid, identify
    lid, rng = load_lid(), np.random.default_rng(seed)
    for ix in POOL:
        t = pq.read_table(world.path("pool", "warc", f"{ix:03d}.parquet"), columns=["doc", "text"]).to_pandas()
        pick = rng.random(len(t)) < share
        for doc, text, p in zip(t.doc, t.text, pick):
            if p and text.strip() and identify(text, lid)[2] > 0.65:
                if ids is not None: ids.append(int(doc))
                yield text


def fineweb_texts():
    warcs = {w["warc"] + ".warc.gz" for w in world.warcs()[:200]}
    f = pq.ParquetFile(world.path("curated", "fineweb_2024-30_000_00000.parquet"))
    for rg in range(f.metadata.num_row_groups):
        t = f.read_row_group(rg, columns=["text", "file_path"]).to_pandas()
        for text, fp in zip(t.text, t.file_path):
            if fp.rsplit("/", 1)[-1] in warcs: yield text


def random_like(recipe, like, seed=0):
    """Random pages kept by MinHash, in random order, until the token count of tok/<like> is reached."""
    import tokenizer as TK
    tk, goal, n = TK.load(), os.path.getsize(world.path("tok", like + ".bin")) // 2, 0
    keep = np.asarray(world.kept(recipe, "minhash"))
    pick = set(np.random.default_rng(seed).permutation(keep)[: int(len(keep) * 0.6)].tolist())
    texts = {}
    for ix in POOL:
        t = pq.read_table(world.path("texts", recipe, f"{ix:03d}.parquet")).to_pandas()
        texts.update({d: x for d, x in zip(t.doc, t.text) if d in pick})
    for d in np.random.default_rng(seed).permutation(keep):
        if n >= goal: break
        if d in texts:
            n += len(tk.encode(texts[d]).ids) + 1; yield texts[d]
    assert n >= goal, f"random_like: only {n} of {goal} tokens"


SOURCES = {"raw": raw_texts, "first": lambda: kept_texts("first", "quality"),
           "first_noqual": lambda: kept_texts("first", "minhash"), "fineweb": fineweb_texts,
           "first_wet": lambda: kept_texts("first_wet", "minhash"), "raw_wet": lambda: raw_texts(kind="wet"),
           "first_wet_q": lambda: kept_texts("first_wet", "quality"), "raw_en": raw_en_texts,
           "first_r": lambda: random_like("first", "first"), "first_wet_r": lambda: random_like("first_wet", "first_wet_q")}

if __name__ == "__main__":
    name = sys.argv[1]
    n = tokens.write(name, SOURCES[name]())
    print(json.dumps({"recipe": name, "tokens": n, "docs": len(np.fromfile(world.path("tok", name) + ".idx", dtype=np.int64)) - 1}))
