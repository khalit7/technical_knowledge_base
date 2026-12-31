"""Lesson 19, section 7's worked example, computed with MosaicML Streaming 0.13.0's own partition code
(src/inputs/streaming_0.13.0_partition_orig.py, get_partitions_orig, copied unchanged) for 32 samples, 4 canonical
nodes, a global batch of 8 (one rank per node, one worker per rank) on 1, 2, 4 and 8 physical nodes, and 3 (which raises).
The partition returns POSITIONS 0..31 (range c of canonical node c is positions 8c..8c+7); the library then maps each
position through its shuffle (np.where(ids != -1, shuffle[ids], -1), batching/random.py line 69), which permutes only
inside each canonical node's range. The shuffle here is an illustrative seeded permutation inside each range (the
library's py1e differs in detail); the partition is exact. Writes work/s7_example.json.
usage: python3 -I s7_example.py <path to streaming_0.13.0_partition_orig.py>"""
import importlib.util, json, os, sys
import numpy as np
spec = importlib.util.spec_from_file_location("orig", sys.argv[1]); orig = importlib.util.module_from_spec(spec); spec.loader.exec_module(orig)
N, C, GB = 32, 4, 8
rng = np.random.default_rng(19)
shuffle = np.concatenate([8 * c + rng.permutation(8) for c in range(C)])   # samples stay inside their range
ranges = [list(range(8 * c, 8 * c + 8)) for c in range(C)]
out = dict(N=N, C=C, GB=GB, ranges=ranges, shuffled=[shuffle[8 * c:8 * c + 8].tolist() for c in range(C)])
glob = None
for P in (1, 2, 4, 8, 3):
    try:
        ids = orig.get_partitions_orig(N, C, P, 1, 1, GB // P if GB % P == 0 else 1)
    except ValueError as e:
        out[f"P{P}"] = dict(error=str(e)); continue
    # ids: (nodes, ranks, workers, batches, batch): step 1 is batch 0 of every node
    pos = ids[:, 0, 0, :, :]                                  # (nodes, batches, per-node batch)
    step = [[int(x) for x in pos[n, 0]] for n in range(P)]
    steps_all = [[[int(x) for x in pos[n, b]] for n in range(P)] for b in range(pos.shape[1])]
    seq = [x for b in steps_all for n in b for x in n]       # positions in the order of the global batches
    out[f"P{P}"] = dict(step1_positions=step, step1_samples=[[int(shuffle[x]) for x in n] for n in step],
                        step1_global_sorted=sorted(x for n in step for x in n),
                        ranges_of_node=[sorted({x // 8 for b in steps_all for x in b[n]}) for n in range(P)])
    out[f"P{P}"]["positions_of_node"] = [sorted(x for b in steps_all for x in b[n]) for n in range(P)]
    g = [sorted(x for n in b for x in n) for b in steps_all]
    if glob is None: glob = g
    out[f"P{P}"]["same_global_batches_as_P1"] = g == glob
out["global_order_positions"] = [x for t in range(8) for x in (8 * c + t for c in range(C))]
json.dump(out, open(os.path.expanduser("~/kb_data/data/l19/work/s7_example.json"), "w"), indent=1)
print(json.dumps({k: v for k, v in out.items()}, indent=None)[:3000])
