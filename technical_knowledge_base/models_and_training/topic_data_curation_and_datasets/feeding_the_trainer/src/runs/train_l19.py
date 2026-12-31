"""Run the world's train.py unchanged except for the order in which the documents are read, with ten more reference sets
measured at every evaluation: refs/bucket_0..9 (held-out FineWeb rows of each quality bucket, prep.py).
The order comes from work/order_<ORDER>.npy (orders.py): the documents are joined in that order, once, and cut to the
run's token count, exactly as the world's tokens.stream joins its seeded permutation.
usage: DC_WORLD=~/kb_data/data/l19/w ORDER=sorted python -B train_l19.py --recipe fineweb --seed 0 --tokens 160e6 --evals 10 --name l19_sorted_s0"""
import os, sys, runpy
import numpy as np
W = os.path.expanduser("~/tech_knowledge_base/technical_knowledge_base/models_and_training/topic_data_curation_and_datasets/src/world")
sys.path.insert(0, W)
import world, tokens, eval as E
assert world.ROOT.rstrip("/").endswith("l19/w")
ORDER = os.environ["ORDER"]
order = np.load(os.path.expanduser(f"~/kb_data/data/l19/work/order_{ORDER}.npy"))


def stream(name, n_tokens, seed):
    assert name == "fineweb"
    data = np.memmap(world.path("tok", name) + ".bin", dtype=np.uint16, mode="r")
    starts = np.fromfile(world.path("tok", name) + ".idx", dtype=np.int64)
    out, have = [], 0
    for d in order:
        piece = data[starts[d]:starts[d + 1]]; out.append(piece); have += len(piece)
        if have >= n_tokens: break
    assert have >= n_tokens, (have, n_tokens)
    return np.concatenate(out)[:n_tokens], n_tokens / have


tokens.stream = stream
E.REFS.extend(f"bucket_{b}" for b in range(10))     # Bench(refs=REFS) shares this list object
sys.argv = [W + "/train.py"] + sys.argv[1:]
runpy.run_path(W + "/train.py", run_name="__main__")
