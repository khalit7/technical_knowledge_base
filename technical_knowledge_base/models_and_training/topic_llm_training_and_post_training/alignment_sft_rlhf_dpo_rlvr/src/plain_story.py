"""plain_story.py: the plain-story loss this lesson reports for forgetting, lesson 8's measure (its plain_normalised.py,
imported, not copied), field "as is" / other_tokens_loss: every TinyStories validation story unchanged, scored alone after
<|endoftext|> (cut to 256 positions), no <|endoftext|> target, newline tokens left out of the mean. This keeps the format
habits SFT teaches (the blank-line paragraph break, the end token) out of the number. robin-base reads 1.325, robin-sft 1.432.
GPU, under the bench lock:  SCRIPT=plain_story.py sh run.sh   (writes out/plain_story.json)"""
import json, os, sys, time
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.normpath(os.path.join(HERE, "../../src/world")))
sys.path.insert(0, os.path.normpath(os.path.join(HERE, "../../supervised_fine_tuning/src")))
import torch  # noqa: E402
import pyarrow.parquet as pq  # noqa: E402
import common as C  # noqa: E402
import plain_normalised as PN  # noqa: E402

MODELS = ["robin-base", "robin-sft", "robin-dpo", "l10-seed1", "l10-seed2", "l10-beta0.01", "l10-beta0.03", "l10-beta0.3", "l10-beta1",
          "l10-noref", "l10-ep4", "l10-ipo", "l10-simpo", "l10-online3", "l10-online6"]

def main():
    t0 = time.time()
    val = [s.strip() for s in pq.read_table(os.path.join(C.DL, PN.VAL)).column("text").to_pylist() if s and s.strip()]
    tok = C.tokenizer()
    nl = torch.tensor(sorted(i for i in range(C.BASE_VOCAB) if "\n" in tok.decode([i]))).cuda()
    seqs = [([C.EOT] + e.ids)[:C.CTX + 1] for e in tok.encode_batch(val)]
    res = {"_note": __doc__.split("GPU")[0].strip(), "models": {}}
    for name in MODELS:
        if not os.path.exists(os.path.join(C.CKPT, name + ".pt")):
            continue
        m = C.load(name).eval()
        s = PN.score(m, seqs, nl)
        res["models"][name.replace("l10-", "")] = {"plain_story_loss": s["other_tokens_loss"], "raw_as_is": s["loss"]}
        print(name, res["models"][name.replace("l10-", "")], round(time.time() - t0), "s", flush=True)
        del m; torch.cuda.empty_cache()
    json.dump(res, open(os.path.join(HERE, "out/plain_story.json"), "w"), indent=1)

if __name__ == "__main__":
    main()
