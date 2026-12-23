"""score.py: every free measure of every pool answer, and the reward model's scores on lesson 7's gold slice (CPU).

For each of the 5,120 pool answers (pool.py): the word rule (all three words, common.word_score), uses of the requested
words (any accepted form; the count the training course's lessons 11 and 12 use), repeated word 3-grams
(common.repeated_trigrams), answer tokens, whether it ended by itself, the reward model's score, and owl's reading loss.

The reward model is the training course's lesson 10 reward model (l10-rm: robin-sft's body with a scalar head, trained
with the Bradley-Terry loss on the world's 12,680 judged pairs, where more requested words wins and then fewer repeated
3-grams). Loaded with that lesson's own RM class (imported, not copied), run on the CPU in float32.
owl's reading loss: owl-base (88M weights, pretrained on the same stories, never fine-tuned) reads the answer as a plain
story, <|endoftext|> + its tokens; mean next-token loss over the story's tokens, nats per token (the training course's
lesson 12 measure, the same recipe on the CPU).

Also scores, with the reward model, both stories of each of lesson 7's 80 gold-slice pairs (robin-dpo's and
robin-grpo's answer 0 to the same request, from lesson 7's items.json), so the reward model can be measured as a judge.

  OMP_NUM_THREADS=4 nice -n 15 ~/kb_data/llm_training/venv/bin/python score.py
Writes $EVAL_L9/pool_robin-sft_scored.json (big, outside the repo) and out/gold_slice_rm.json (small).
"""
import json, os, sys, time

import torch
import torch.nn.functional as F

HERE = os.path.dirname(os.path.abspath(__file__))
WORLD = os.path.normpath(os.path.join(HERE, "../../../../../models_and_training/topic_llm_training_and_post_training/src/world"))
L10 = os.path.normpath(os.path.join(WORLD, "../../alignment_sft_rlhf_dpo_rlvr/src"))
sys.path.insert(0, WORLD)
sys.path.insert(0, L10)
import common as C  # noqa: E402
import dpo_runs as DR  # noqa: E402  (defines only; nothing runs on import)

BIG = os.environ.get("EVAL_L9", os.path.expanduser("~/kb_data/evaluation/l9"))
L7 = os.environ.get("EVAL_L7", os.path.expanduser("~/kb_data/evaluation/l7"))
OUT = os.path.join(HERE, "out")
os.makedirs(OUT, exist_ok=True)


def mentions(words, text):
    forms = [C._forms(w.lower()) for w in words]
    return sum(1 for t in C._WORD.findall(text.lower()) if any(t in f for f in forms))


@torch.no_grad()
def rm_model():
    body = C.load("l10-rm-body", device="cpu")
    rm = DR.RM(body)
    rm.head.load_state_dict(torch.load(os.path.join(C.CKPT, "l10-rm-head.pt"), map_location="cpu", weights_only=True))
    return rm.eval()


@torch.no_grad()
def rm_scores(rm, words_l, texts):
    seqs = [C.prompt_ids(w) + C.encode(t) + [C.END] for w, t in zip(words_l, texts)]
    out = []
    for i in range(0, len(seqs), 64):
        out += rm(seqs[i:i + 64], "cpu").tolist()
    return out


@torch.no_grad()
def owl_losses(texts):
    owl = C.load("owl-base", device="cpu")
    seqs = [([C.EOT] + C.encode(t))[:C.CTX + 1] for t in texts]
    per = []
    for i in range(0, len(seqs), 32):
        bb = seqs[i:i + 32]
        T = max(len(s) for s in bb) - 1
        x = torch.full((len(bb), T), C.EOT, dtype=torch.long); y = x.clone(); mk = torch.zeros(len(bb), T)
        for j, s in enumerate(bb):
            n = len(s) - 1
            x[j, :n] = torch.tensor(s[:-1]); y[j, :n] = torch.tensor(s[1:]); mk[j, :n] = 1
        lg = owl(x)[0]
        l = F.cross_entropy(lg.float().reshape(-1, C.VOCAB), y.reshape(-1), reduction="none").view_as(mk)
        per += ((l * mk).sum(1) / mk.sum(1).clamp(min=1)).tolist()
    return per


def main():
    torch.set_num_threads(int(os.environ.get("OMP_NUM_THREADS", "4")))
    rows = [json.loads(l) for l in open(os.path.join(BIG, "pool_robin-sft.jsonl"))]
    rows.sort(key=lambda r: (r["p"], r["k"]))
    assert len(rows) == 80 * 64, len(rows)
    t0 = time.time()
    rm = rm_model()
    words_l, texts = [r["words"] for r in rows], [r["text"] for r in rows]
    rs = rm_scores(rm, words_l, texts)
    print("rm", f"{time.time() - t0:.0f} s", flush=True)
    # the gold slice pairs, for the reward model as a judge
    items = json.load(open(os.path.join(L7, "items.json")))["robin"]
    gs = []
    for p in range(200):
        if p % 5 not in (0, 2):
            continue
        e = items[p]; q = e["pairs"][0]
        a, b, c = rm_scores(rm, [e["words"]] * 3, [q["dpo"], q["grpo"], e["ref"]])
        gs.append({"p": p, "rm_dpo": round(a, 4), "rm_grpo": round(b, 4), "rm_ref": round(c, 4),
                   "len_dpo": q["dpo_len"], "len_grpo": q["grpo_len"]})
    json.dump({"note": "lesson 10's reward model on lesson 7's 80 gold-slice pairs (answer 0) and on the dataset's story",
               "pairs": gs}, open(os.path.join(OUT, "gold_slice_rm.json"), "w"), indent=0)
    del rm
    t1 = time.time()
    ol = owl_losses(texts)
    print("owl", f"{time.time() - t1:.0f} s", flush=True)
    out = []
    for r, s, o in zip(rows, rs, ol):
        ids = r["ids"]
        out.append({"p": r["p"], "k": r["k"], "rule": C.word_score(r["words"], r["text"])[1],
                    "used": sum(C.words_used(r["words"], r["text"])), "uses": mentions(r["words"], r["text"]),
                    "repeats": C.repeated_trigrams(r["text"]), "tokens": len(ids),
                    "ended": int(bool(ids) and ids[-1] in (C.END, C.EOT)), "rm": round(s, 4), "owl": round(o, 4)})
    json.dump({"policy": "robin-sft", "n_prompts": 80, "k": 64, "rows": out},
              open(os.path.join(BIG, "pool_robin-sft_scored.json"), "w"))
    print("done", len(out), flush=True)


if __name__ == "__main__":
    main()
