"""Shared paths and helpers for lesson 15's sparrow generations.
Large files live under $DC_WORLD (default ~/kb_data/data/l15/w): tok/<name>.bin|.idx (uint16 tokens, documents
joined by <|endoftext|> = 0, as the world's tokens.py writes them), runs/<name>/ (result.json, model.pt)."""
import os, sys, json
import numpy as np
REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), *[".."] * 6))
WORLD_CODE = os.path.join(REPO, "technical_knowledge_base/models_and_training/topic_data_curation_and_datasets/src/world")
sys.path.insert(0, WORLD_CODE)
os.environ.setdefault("DC_WORLD", os.path.expanduser("~/kb_data/data/l15/w"))
ROOT = os.environ["DC_WORLD"]
WORLD_TOK = os.path.expanduser("~/kb_data/data/world/tok")       # read only: the world's FineWeb rows tokens
BUDGET = 20_000_000          # tokens seen by every generation's model (accumulate: (k+1) x this)
EOT = 0


def tok(name, ext):
    return os.path.join(ROOT, "tok", f"{name}.{ext}")


def load_tok(name):
    data = np.memmap(tok(name, "bin"), dtype=np.uint16, mode="r")
    starts = np.fromfile(tok(name, "idx"), dtype=np.int64)
    return data, starts


def write_docs(name, docs):
    """docs: list of uint16 arrays, each ending in EOT. Writes tok/<name>.bin/.idx atomically; returns token count."""
    os.makedirs(os.path.join(ROOT, "tok"), exist_ok=True)
    starts, n = [], 0
    with open(tok(name, "bin") + ".part", "wb") as f:
        for d in docs:
            d = np.asarray(d, dtype=np.uint16); assert d[-1] == EOT
            starts.append(n); n += len(d); d.tofile(f)
    os.replace(tok(name, "bin") + ".part", tok(name, "bin"))
    np.array(starts + [n], dtype=np.int64).tofile(tok(name, "idx") + ".part")   # the index last: it marks the corpus done
    os.replace(tok(name, "idx") + ".part", tok(name, "idx"))
    return n


def docs_of(name):
    data, starts = load_tok(name)
    return [np.array(data[starts[i]:starts[i + 1]]) for i in range(len(starts) - 1)]


def concat(out, names):
    """A pool: every document of each token file, in order (accumulate keeps them all)."""
    docs = []
    for nm in names: docs += docs_of(nm)
    return write_docs(out, docs)
