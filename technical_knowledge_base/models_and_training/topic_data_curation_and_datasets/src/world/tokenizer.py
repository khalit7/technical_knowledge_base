"""sparrow's tokenizer: byte-level BPE with 16,384 tokens, trained once on a sample of the pool and fixed for the course.
Token 0 is <|endoftext|>, put between documents. Sample: every third English page (language ID passed, before
the rule filters; doc id divisible by 3) of 24 pool WARCs spread over the pool (SAMPLE), in Common Crawl's WET text:
English web text before any extraction or rule choice, so the tokenizer favours no recipe."""
import os, sys
from tokenizers import Tokenizer, models, pre_tokenizers, decoders, trainers

FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "tokenizer.json")
EOT = 0
SAMPLE = [0, 1, 2, 3, 4, 5, 6, 7, 89, 90, 91, 92, 93, 94, 95, 96, 177, 178, 179, 180, 181, 182, 183, 184]


def load():
    return Tokenizer.from_file(FILE)


def train(texts):
    tok = Tokenizer(models.BPE())
    tok.pre_tokenizer = pre_tokenizers.ByteLevel(add_prefix_space=False)
    tok.decoder = decoders.ByteLevel()
    tr = trainers.BpeTrainer(vocab_size=16384, special_tokens=["<|endoftext|>"], min_frequency=2,
                             initial_alphabet=pre_tokenizers.ByteLevel.alphabet(), show_progress=False)
    tok.train_from_iterator(texts, tr)
    tok.save(FILE)
    return tok


if __name__ == "__main__":                       # python tokenizer.py  (builds tokenizer.json)
    import pyarrow.parquet as pq
    sys.path.insert(0, os.path.dirname(FILE)); import world
    texts = []
    for ix in SAMPLE:
        ok = set(pq.read_table(world.path("ids", "first_wet", "per_warc", f"{ix:03d}.parquet")).to_pandas()
                 .query("stage == '' or stage == 'rules'").doc)
        texts += [d["text"] for d in world.read_docs(ix, "wet", ("doc", "text")) if d["doc"] in ok and d["doc"] % 3 == 0]
    print(len(texts), sum(map(len, texts)) / 1e6, "M chars")
    train(texts)
