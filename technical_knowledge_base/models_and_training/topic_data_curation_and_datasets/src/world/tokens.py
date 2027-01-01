"""Turn a list of kept documents into sparrow's training tokens.
A recipe's tokens live in tok/<name>.bin (uint16, documents joined by <|endoftext|>) with tok/<name>.idx
(start of each document). A training run reads them in a seeded order (stream())."""
import os, numpy as np
import tokenizer as T
import world


def write(name, texts, threads=int(os.environ.get("DC_THREADS", "1"))):
    """texts: iterable of strings (in id order). Writes the token file; returns the token count."""
    os.environ["RAYON_NUM_THREADS"] = str(threads)
    tok, path = T.load(), world.path("tok", name)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    starts, n = [], 0
    with open(path + ".bin.part", "wb") as f:
        batch = []
        def flush():
            nonlocal n
            for e in tok.encode_batch(batch):
                ids = np.array(e.ids + [T.EOT], dtype=np.uint16); starts.append(n); n += len(ids); ids.tofile(f)
            batch.clear()
        for t in texts:
            batch.append(t)
            if len(batch) == 2000: flush()
        flush()
    np.array(starts + [n], dtype=np.int64).tofile(path + ".idx")
    os.replace(path + ".bin.part", path + ".bin")
    return n


def size(name):
    return os.path.getsize(world.path("tok", name) + ".bin") // 2


def stream(name, n_tokens, seed):
    """n_tokens training tokens: documents in a random order drawn from `seed`, reshuffled at every pass
    over the recipe (an epoch). Returns the tokens and the number of epochs (fractional)."""
    data = np.memmap(world.path("tok", name) + ".bin", dtype=np.uint16, mode="r")
    starts = np.fromfile(world.path("tok", name) + ".idx", dtype=np.int64)
    rng, out, have = np.random.default_rng(seed), [], 0
    while have < n_tokens:
        for d in rng.permutation(len(starts) - 1):
            piece = data[starts[d]:starts[d + 1]]; out.append(piece); have += len(piece)
            if have >= n_tokens: break
    return np.concatenate(out)[:n_tokens], n_tokens / len(data)
