"""plain_normalised.py: the story-words loss, the forgetting figure for SFT (lessons 8, 9, 10 and 13 read its output).

USE models[<run>]["as is"]["other_tokens_loss"]: every TinyStories validation story, unchanged, scored alone after
<|endoftext|> (cut to robin's 256 positions), with newline tokens and <|endoftext|> left out of the average. It is the
loss on the story's words. Do NOT use "normalised": that variant also replaces the blank-line paragraph break "\\n\\n"
by "\\n" (the only break TinyStories-Instruct uses), which takes robin-base out of its own format (it then pays about
4.6 nats on the token after each single newline) and raises its baseline, hiding forgetting (review round 5).
Why newlines are left out: TinyStories validation breaks paragraphs with a blank line, which SFT teaches robin to
stop expecting; and each story ends with <|endoftext|>, which robin-sft replaces with <|end|>. Both are format.
GPU, bf16 like common.heldout_loss, under the bench lock:  $P plain_normalised.py   (writes out/plain_normalised.json)"""
import json, os, sys, time
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.normpath(os.path.join(HERE, "../../src/world")))
import torch  # noqa: E402
import torch.nn.functional as F  # noqa: E402
import pyarrow.parquet as pq  # noqa: E402
import common as C  # noqa: E402

VAL = "validation-00000-of-00001-869c898b519ad725.parquet"
MODELS = ("robin-base", "robin-sft", "l8-ep1", "l8-ep4", "l8-ep8", "l8-ep16", "l8-replay8", "l8-n300", "l8-n1000", "l8-n3000",
          "l8-lr3e-5", "l8-lr1e-4", "l8-lr1e-3", "l8-rft", "l8-rft_control", "l8-rft_sameprompts", "l8-seed1", "l8-seed2")


def batches(seqs, bs=256):
    by = {}
    for s in seqs:
        by.setdefault(len(s), []).append(s)
    for L, g in by.items():
        for i in range(0, len(g), bs):
            yield torch.tensor(g[i:i + bs])


@torch.no_grad()
def score(m, seqs, nl):
    tot = n = nlt = nln = 0
    for xy in batches(seqs):
        xy = xy.cuda()
        with torch.autocast("cuda", dtype=torch.bfloat16):
            lg = m(xy[:, :-1])[0]
        y = xy[:, 1:]; l = F.cross_entropy(lg.float().reshape(-1, C.VOCAB), y.reshape(-1), reduction="none").view_as(y)
        mk = torch.isin(y, nl)
        tot += float(l.sum()); n += l.numel(); nlt += float(l[mk].sum()); nln += int(mk.sum())
    return {"loss": round(tot / n, 4), "targets": n, "newline_share": round(nln / n, 4), "newline_mean_loss": round(nlt / max(nln, 1), 3),
            "other_tokens_loss": round((tot - nlt) / (n - nln), 4)}


def main():
    t0 = time.time()
    val = [s.strip() for s in pq.read_table(os.path.join(C.DL, VAL)).column("text").to_pylist() if s and s.strip()]
    tok = C.tokenizer()
    nl = torch.tensor(sorted(i for i in range(C.BASE_VOCAB) if "\n" in tok.decode([i]))).cuda()
    sets = {}
    for k, f in (("as is", lambda t: t), ("normalised", lambda t: t.replace("\n\n", "\n"))):
        texts = [f(t) for t in val]
        sets[k] = [([C.EOT] + e.ids)[:C.CTX + 1] for e in tok.encode_batch(texts)]
    res = {"_note": "Story-words loss (lesson 8, review round 5; lessons 9, 10 and 13 read this file). USE "
                    "models[run]['as is']['other_tokens_loss']: every TinyStories validation story unchanged, scored alone "
                    "after <|endoftext|>, cut to 256 positions, newline tokens and <|endoftext|> left out. Do NOT use "
                    "'normalised' (blank lines made single): it takes robin-base out of its own format and raises its "
                    "baseline. 'loss' is the same stories with every target but <|endoftext|>.",
           "stories": len(val), "stories_with_blank_line": sum("\n\n" in t for t in val), "models": {}}
    for name in MODELS:
        m = C.load(name).eval()
        res["models"][name] = {k: score(m, s, nl) for k, s in sets.items()}
        print(name, res["models"][name], round(time.time() - t0), "s", flush=True)
        del m; torch.cuda.empty_cache()
    json.dump(res, open(os.path.join(HERE, "out/plain_normalised.json"), "w"), indent=1)


if __name__ == "__main__":
    main()
