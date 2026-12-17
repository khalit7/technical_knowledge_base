"""plain_norm.py: lesson 8's plain-story loss without SFT's format habits, for this lesson's models.

The world's plain-story loss counts two format habits SFT teaches (the blank-line paragraph break and the story's
<|endoftext|>) as forgetting. Lesson 8's plain_normalised.py scores every TinyStories validation story alone, unchanged,
after <|endoftext|>, with no <|endoftext|> target, and reports the loss on every token but the newlines
("as is", other_tokens_loss): the forgetting figure. (Its "normalised" set, which turns "\\n\\n" into "\\n", was found
biased in lesson 8's review and is not used.) This script reuses that scoring unchanged on the LoRA runs and merges.
GPU, under the bench lock:  sh run.sh plain_norm.py <python>   (writes out/plain_norm.json)"""
import json, os, sys, time
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.normpath(os.path.join(HERE, "../../supervised_fine_tuning/src")))
import plain_normalised as PN  # noqa: E402
import torch  # noqa: E402
import pyarrow.parquet as pq  # noqa: E402
C = PN.C

MODELS = ["l9-r%d_lr3e-3" % r for r in (1, 2, 4, 8, 16, 32, 64)] + [
    "l9-r16_lr3e-3_s1", "l9-r16_lr3e-3_s2", "l9-r1_lr1e-3", "l9-r16_lr1e-3", "l9-r16_lr1e-2", "l9-r64_lr1e-2",
    "l9-t_mlp_r16", "l9-t_attn_r20", "l9-t_qv_r40",
    "l9-tv25", "l9-tv50", "l9-tv75", "l9-tv125", "l9-tv150", "l9-soup3", "l9-ties3",
    "l8-seed1", "l8-seed2", "robin-base", "robin-sft"]   # the last two re-check lesson 8's figures


def main():
    t0 = time.time()
    val = [s.strip() for s in pq.read_table(os.path.join(C.DL, PN.VAL)).column("text").to_pylist() if s and s.strip()]
    tok = C.tokenizer()
    nl = torch.tensor(sorted(i for i in range(C.BASE_VOCAB) if "\n" in tok.decode([i]))).cuda()
    seqs = [([C.EOT] + e.ids)[:C.CTX + 1] for e in tok.encode_batch(val)]
    res = {"_note": "lesson 8's plain_normalised.py 'as is' set: each story alone, unchanged, no <|endoftext|> target; "
                    "the forgetting figure is other_tokens_loss (newline tokens left out)",
           "stories": len(val), "models": {}}
    for name in MODELS:
        m = C.load(name).eval()
        res["models"][name] = PN.score(m, seqs, nl)
        print(name, res["models"][name], round(time.time() - t0), "s", flush=True)
        del m; torch.cuda.empty_cache()
    json.dump(res, open(os.path.join(HERE, "out/plain_norm.json"), "w"), indent=1)


if __name__ == "__main__":
    main()
