"""Lesson 14: clean the rephrasings, join them into documents, and write the training mixes (CPU).

Cleaning (counted, nothing silent): a leading line that only announces the answer ("Here is a paraphrased version:",
"Sure! Here's ...:", "Paraphrase:", also inside **bold**) is removed; an output that is empty after that is dropped, and
so is an output that reached the 1,024-token cap (incomplete, as Nemotron-CC drops them); the dropped segment is then
missing from its rephrased document. Markdown the generator writes (Q/A's **Question:**) is kept (Nemotron-CC strips it;
we keep the generator's text as written and say so). A rephrased document = its segments' outputs in order, joined by a blank line.

Mixes (tok/<name>.bin under $DC_WORLD = ~/kb_data/data/l14/w; documents shuffled again at every pass by tokens.stream):
  l14_real  the real pool (copied from lesson 11's l11_e8; not written here)
  l14_med   real pool + its WRAP-medium rephrasing                       (arm b)
  l14_two   real pool twice + WRAP-medium + WRAP-qa rephrasings           (arm c: real read as often as in b,
            each rephrasing read half as often as b's one rephrasing). Matched to (b) in sparrow's tokens: if the Q/A
            rewrites are longer than the Medium ones, only a random subset of pages (seed 14) keeps its Q/A rewrite, so
            that Q/A tokens = Medium tokens; then (c) holds exactly twice (b)'s tokens, its real pages are read as often
            as in (b) and its synthetic share is (b)'s. If Q/A is shorter by more than 1%, the script stops (decide then).
usage: DC_WORLD=~/kb_data/data/l14/w nice -n 15 python -B build_mixes.py med|two
"""
import glob, json, os, re, sys
import numpy as np, pandas as pd

W = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../../src/world"))  # the course world
sys.path.insert(0, W)
os.environ.setdefault("DC_WORLD", os.path.expanduser("~/kb_data/data/l14/w"))
import world, tokens
assert world.ROOT.rstrip("/").endswith("l14/w")
L = os.path.expanduser("~/kb_data/data/l14")
PRE = re.compile(r"^\s*(?:(?:sure|certainly|of course)[!,.]?\s*)?\**(?:here(?:'s| is| are)\b[^\n]{0,80}?|paraphrase[d]?(?: version)?|rephrased(?: version)?)\s*\**\s*:\s*\**\s*\n",
                 re.I)


def load_style(style):
    files = sorted(glob.glob(f"{L}/gen/{style}/shard_*.parquet"))
    seg = pd.read_parquet(f"{L}/gen/segments.parquet", columns=["doc", "seg"])
    df = pd.concat([pd.read_parquet(f) for f in files], ignore_index=True)
    assert len(df) == len(seg), f"{style}: {len(df)} outputs for {len(seg)} segments (generation not finished?)"
    return df


def clean(df):
    pre = df.output.str.match(PRE)
    out = df.output.str.replace(PRE, "", n=1, regex=True).str.strip()
    cut = (df.finish == "length").to_numpy()
    stats = dict(segments=len(df), preamble_removed=int(pre.sum()), empty_dropped=int(((out == "") & ~cut).sum()),
                 cut_at_limit=int(cut.sum()), cut_share=round(float(cut.mean()), 5), out_tokens_generator=int(df.out_tokens.sum()),
                 in_tokens_generator=int(df.in_tokens.sum()), out_tokens_median=int(df.out_tokens.median()),
                 out_tokens_p99=int(df.out_tokens.quantile(0.99)), out_tokens_max=int(df.out_tokens.max()))
    df = df.assign(output=out)[(out != "") & ~cut]
    stats["segments_kept"] = int(len(df))
    docs = df.sort_values(["doc", "seg"]).groupby("doc", sort=True).output.apply(lambda s: "\n\n".join(s))
    stats["documents"] = int(len(docs))
    return docs, stats


def sparrow_lengths(texts):
    import tokenizer as TK
    os.environ["RAYON_NUM_THREADS"] = "6"
    tk = TK.load()
    return np.array([len(e.ids) + 1 for e in tk.encode_batch(list(texts))], dtype=np.int64)   # +1: the end-of-document token


def main(which):
    pool = pd.read_parquet(f"{L}/gen/pool.parquet")
    real = pool.text.tolist()
    rep = {}
    med, rep["medium"] = clean(load_style("medium"))
    med.to_frame("text").reset_index().to_parquet(f"{L}/gen/medium_docs.parquet")
    lm = sparrow_lengths(med.tolist()); rep["medium"]["sparrow_tokens"] = int(lm.sum())
    if which == "med":
        texts = real + med.tolist()
    else:
        qa, rep["qa"] = clean(load_style("qa"))
        qa.to_frame("text").reset_index().to_parquet(f"{L}/gen/qa_docs.parquet")
        lq = sparrow_lengths(qa.tolist()); rep["qa"]["sparrow_tokens"] = int(lq.sum())
        M, Q = int(lm.sum()), int(lq.sum())
        if Q < M * 0.99:
            sys.exit(f"Q/A rewrites shorter than Medium in sparrow tokens ({Q:,} < {M:,}): matching not designed for this case; decide")
        order = np.random.default_rng(14).permutation(len(qa))
        cum = np.cumsum(lq[order]); k = int(np.searchsorted(cum, M, side="right"))
        if k < len(order) and abs(cum[k] - M) < abs((cum[k - 1] if k else 0) - M): k += 1
        keep = np.sort(order[:k]); qa_used = qa.iloc[keep]
        rep["qa"].update(documents_used=int(len(qa_used)), share_of_pages_used=round(len(qa_used) / len(qa), 4),
                         sparrow_tokens_used=int(lq[keep].sum()))
        qa_used.to_frame("text").reset_index().to_parquet(f"{L}/gen/qa_docs_used.parquet")
        texts = real + real + med.tolist() + qa_used.tolist()
    name = f"l14_{which}"
    os.environ["DC_THREADS"] = "6"
    n = tokens.write(name, texts)
    real_tok = tokens.size("l14_real")
    k_real = 1 if which == "med" else 2
    syn = n - real_tok * k_real
    B = 4882 * 32 * 1024
    rep.update(name=name, documents=len(texts), tokens=n, real_tokens_per_pass=real_tok * k_real,
               synthetic_tokens_per_pass=syn, synthetic_share=round(syn / n, 4), passes_at_160M=round(B / n, 3),
               real_reads=round(B / n * k_real, 3), synthetic_reads=round(B / n, 3))
    if which == "two":   # print and check the match with (b)
        b = json.load(open(f"{L}/work/mix_med.json"))
        rep["match_with_b"] = dict(real_reads_b=b["real_reads"], real_reads_c=rep["real_reads"],
                                   share_b=b["synthetic_share"], share_c=rep["synthetic_share"])
        print("MATCH (b) vs (c):", rep["match_with_b"], flush=True)
        assert abs(b["real_reads"] - rep["real_reads"]) < 0.02 and abs(b["synthetic_share"] - rep["synthetic_share"]) < 0.005, rep["match_with_b"]
    json.dump(rep, open(f"{L}/work/mix_{which}.json", "w"), indent=1)
    print(json.dumps(rep))


if __name__ == "__main__":
    main(sys.argv[1])
