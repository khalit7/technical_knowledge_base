"""prepare.py: the world's data, from the downloads to token arrays and instruction examples.

  1. TinyStories, 4 train shards + validation (parquet) -> data/train.bin, data/val.bin: uint16 ids, each story
     preceded by <|endoftext|> (id 0), the same encoding as the architecture topic's prepare_data.py (so shard 0
     alone reproduces its recorded sha256).
  2. TinyStories-Instruct validation file -> data/instruct.jsonl: every example with a "Words:" line, as
     {"i": index in the file, "words": [3 words], "story": text}; and runs/splits.json (in the repo): which
     examples are held out for evaluation (200, seeded) and which the post-training stages may use.

Run: python prepare.py   (CPU, about 2 minutes on 8 threads). Downloads must be in dl/ (README: Rebuild).
"""
import hashlib, json, os, random, time

import numpy as np
import pyarrow.parquet as pq

import common as C

SHARDS = ["train-00000-of-00004-2d5a1467fff1081b.parquet", "train-00001-of-00004-5852b56a2bd28fd9.parquet",
          "train-00002-of-00004-a26307300439e943.parquet", "train-00003-of-00004-d243063613e5a057.parquet"]
VAL = "validation-00000-of-00001-869c898b519ad725.parquet"
INSTRUCT = "TinyStories-Instruct-valid.txt"
FIELDS = ("Features:", "Words:", "Summary:", "Random sentence:", "Story:")
N_HELDOUT, SPLIT_SEED = 200, 2026


def stories(fn):
    return [s.strip() for s in pq.read_table(os.path.join(C.DL, fn)).column("text").to_pylist() if s and s.strip()]


def tokenize(texts):
    tok = C.tokenizer()
    ids = []
    for i in range(0, len(texts), 10000):
        for e in tok.encode_batch(texts[i:i + 10000]):
            ids.append(C.EOT); ids.extend(e.ids)
    return np.array(ids, dtype=np.uint16)


def parse_instruct(path):
    """Examples are separated by <|endoftext|>; fields come in any order; the story runs until the next field."""
    raw = open(path, encoding="utf-8").read().split("<|endoftext|>")
    out = []
    for i, ex in enumerate(raw):
        f, cur = {}, None
        for line in ex.split("\n"):
            head = next((h for h in FIELDS if line.startswith(h)), None)
            if head:
                cur = head[:-1]; f[cur] = [line[len(head):].strip()]
            elif cur:
                f[cur].append(line)
        if "Words" not in f or "Story" not in f:
            continue
        words = [w.strip() for w in f["Words"][0].split(",") if w.strip()]
        story = "\n".join(x for x in f["Story"]).strip()
        if len(words) == 3 and story:
            out.append({"i": i, "words": words, "story": story})
    return out, len(raw)


def main():
    os.makedirs(C.DATA, exist_ok=True)
    stats = {}
    t = time.time()
    va = tokenize(stories(VAL)); va.tofile(os.path.join(C.DATA, "val.bin"))
    stats["val"] = {"tokens": int(len(va)), "sha256": hashlib.sha256(va.tobytes()).hexdigest()}
    parts, per_shard = [], []
    for fn in SHARDS:
        a = tokenize(stories(fn)); parts.append(a)
        per_shard.append({"file": fn, "tokens": int(len(a)), "sha256": hashlib.sha256(a.tobytes()).hexdigest()})
        print(fn, len(a), round(time.time() - t), "s", flush=True)
    tr = np.concatenate(parts); tr.tofile(os.path.join(C.DATA, "train.bin"))
    stats["train"] = {"tokens": int(len(tr)), "sha256": hashlib.sha256(tr.tobytes()).hexdigest(), "shards": per_shard}

    ex, n_raw = parse_instruct(os.path.join(C.DL, INSTRUCT))
    fit = []
    for e in ex:
        ids, _ = C.chat_example(e["words"], e["story"])
        e["n_tokens"] = len(ids)
        if len(ids) <= C.CTX + 1:        # 256 inputs + 1 target: the whole example, <|end|> included, fits
            fit.append(e)
    with open(os.path.join(C.DATA, "instruct.jsonl"), "w") as f:
        for e in fit:
            f.write(json.dumps(e) + "\n")
    rng = random.Random(SPLIT_SEED)
    order = [e["i"] for e in fit]; rng.shuffle(order)
    held = sorted(order[:N_HELDOUT]); train = sorted(order[N_HELDOUT:])
    byi = {e["i"]: e for e in fit}
    gold = [C.word_score(e["words"], e["story"]) for e in fit]
    C.write_json(os.path.join(C.RUNS, "splits.json"), {
        "about": "TinyStories-Instruct validation file: examples with a 3-word 'Words:' line whose chat example fits "
                 "256+1 tokens. 'heldout' (200, random.Random(2026) shuffle, first 200) is never trained on; "
                 "'train' is the pool SFT, DPO and GRPO draw from. Indices are positions in the file split on <|endoftext|>.",
        "file_examples": n_raw, "with_words": len(ex), "fit_context": len(fit),
        "gold_word_use": round(sum(g[0] for g in gold) / len(gold), 4),
        "gold_all_three": round(sum(g[1] for g in gold) / len(gold), 4),
        "heldout": held, "heldout_words": [byi[i]["words"] for i in held], "train": train})
    stats["instruct"] = {"file_examples": n_raw, "with_words": len(ex), "fit_context": len(fit),
                         "heldout": len(held), "train_pool": len(train),
                         "story_tokens_mean": round(sum(e["n_tokens"] for e in fit) / len(fit), 1)}
    C.write_json(os.path.join(C.RUNS, "data_stats.json"), stats)
    print(json.dumps(stats["instruct"]), round(time.time() - t), "s")


if __name__ == "__main__":
    main()
