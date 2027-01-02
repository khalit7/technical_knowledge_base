"""tokenize_ts.py: magpie's tokenizer and TinyStories in tokens.
1. Byte-level BPE, 8,192 entries, trained on TinyStories' 4 train shards only (so the invented world's names are split into
   pieces by a tokenizer that never saw them), plus a number-only text (below). Digits are pre-split into pairs with an optional leading space (" 1732" is
   " 17" "32", as GPT-2 splits years), so a greater-than answer is one 2-digit token. Id 0 is <|endoftext|>.
   Saved as ./tokenizer.json (in the repo).
2. Every train story encoded once: $IT_WORLD/magpie/data/ts_train.bin (uint16, each story followed by id 0) and
   ts_train_off.npy (start of each story); the validation split likewise (ts_val.bin, ts_val_off.npy).
Usage: RAYON_NUM_THREADS=8 nice -n 15 python tokenize_ts.py   (CPU, a few minutes)"""
import glob, hashlib, json, os, time
import numpy as np, pyarrow.parquet as pq
from tokenizers import Tokenizer, Regex, decoders, models, pre_tokenizers, trainers

IT = os.environ.get("IT_WORLD", os.path.expanduser("~/kb_data/interp/world"))
HERE = os.path.dirname(os.path.abspath(__file__))
D = os.path.join(IT, "magpie", "data"); os.makedirs(D, exist_ok=True)
TS = os.path.join(IT, "dl", "tinystories")

def stories(split):
    pat = "train-*.parquet" if split == "train" else "validation-*.parquet"
    out = []
    for f in sorted(glob.glob(os.path.join(TS, pat))):
        out += [t.strip() for t in pq.read_table(f, columns=["text"]).column(0).to_pylist()]
    return [t for t in out if t]

def make_tokenizer(texts):
    tok = Tokenizer(models.BPE())
    tok.pre_tokenizer = pre_tokenizers.Sequence([pre_tokenizers.Split(Regex(r" ?\d\d?"), behavior="isolated"),
                                                 pre_tokenizers.ByteLevel(add_prefix_space=False, use_regex=True)])
    tok.decoder = decoders.ByteLevel()
    tr = trainers.BpeTrainer(vocab_size=8192, special_tokens=["<|endoftext|>"], initial_alphabet=pre_tokenizers.ByteLevel.alphabet(),
                             show_progress=False)
    # TinyStories has too few numbers for BPE to learn the 2-digit merges (a first try split 1732 into 1 7 3 2), so a
    # number-only text is added to the tokenizer's training (not to magpie's): 20,000 lines of 40 random 2-digit numbers and years.
    R = __import__("random").Random(0)
    nums = [" ".join(f"{R.randint(0, 99):02d}" if R.random() < 0.5 else str(R.randint(1000, 2099)) for _ in range(40)) for _ in range(20000)]
    tok.train_from_iterator(texts + nums, tr)
    return tok

def encode(tok, texts, name):
    ids, off, n = [], [], 0
    for i in range(0, len(texts), 20000):
        for e in tok.encode_batch(texts[i:i + 20000]):
            off.append(n); a = e.ids + [0]; ids.append(np.array(a, dtype=np.uint16)); n += len(a)
    arr = np.concatenate(ids); arr.tofile(os.path.join(D, f"{name}.bin")); np.save(os.path.join(D, f"{name}_off.npy"), np.array(off, dtype=np.int64))
    return dict(stories=len(texts), tokens=int(n), sha256=hashlib.sha256(arr.tobytes()).hexdigest())

def main():
    t0 = time.time(); tr = stories("train"); va = stories("val")
    tok = make_tokenizer(tr); tok.save(os.path.join(HERE, "tokenizer.json"))
    info = dict(vocab=tok.get_vocab_size(), train_seconds=round(time.time() - t0))
    info["train"] = encode(tok, tr, "ts_train"); info["val"] = encode(tok, va, "ts_val")
    chars = sum(len(t) for t in tr[:100000]); toks = sum(len(e.ids) for e in tok.encode_batch(tr[:100000]))
    info["chars_per_token"] = round(chars / toks, 3); info["seconds"] = round(time.time() - t0)
    json.dump(info, open(os.path.join(HERE, "..", "out", "magpie_tokens_ts.json"), "w"), indent=1)
    print(info)

if __name__ == "__main__":
    main()
