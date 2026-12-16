"""check_world.py: recompute the canonical numbers and fail on any mismatch.

  python check_world.py            # everything: needs the GPU (under the bench lock: sh gpu.sh <owner> python check_world.py)
  python check_world.py --no-gpu   # only what the CPU can redo

Checks, in order:
  1. numbers.json and figdata.js equal what build_numbers.py makes from runs/ now (nothing stale, nothing hand-edited);
  2. the token arrays: counts and sha256 of data/train.bin and data/val.bin (shard 0 alone = the architecture topic's hash);
  3. every checkpoint file: its weights' sha256 equals the one its run logged, and its parameter count the ladder's;
  4. the word-use and all-three rates recomputed from the saved samples with common.word_score;
  5. (GPU) every checkpoint's held-out loss recomputed on all of TinyStories validation (equal to 1e-5), and the lesson-0
     samples regenerated with their seeds (identical text);
  6. node check_draw.mjs: world_draw.js's word rule and ladder against the Python reference.
"""
import hashlib, json, os, subprocess, sys

import numpy as np

import common as C
import build_numbers as B

bad, n = [], 0


def check(ok, what):
    global n
    n += 1
    if not ok:
        bad.append(what); print("MISMATCH", what, flush=True)


def main(gpu):
    N = json.load(open(os.path.join(C.HERE, "numbers.json")))
    a, f = B.dumps(B.build(), B.figdata(B.build()))
    check(a == open(os.path.join(C.HERE, "numbers.json")).read(), "numbers.json differs from build_numbers.py output")
    check(f == open(os.path.join(C.HERE, "figdata.js")).read(), "figdata.js differs from build_numbers.py output")
    for name in ("train", "val"):
        arr = np.fromfile(os.path.join(C.DATA, name + ".bin"), dtype=np.uint16)
        check(len(arr) == N["data"][name + "_tokens"], f"{name}.bin token count")
        check(hashlib.sha256(arr.tobytes()).hexdigest() == N["data"][name + "_sha256"], f"{name}.bin sha256")
        if name == "train":
            s0 = N["data"]["shard_tokens"][0]
            check(hashlib.sha256(arr[:s0].tobytes()).hexdigest().startswith("cb0b87ad0d41e379"), "shard 0 = architecture topic's train.bin")
    import torch
    from pretrain import sha_state
    ck = {k: v for k, v in N.get("checkpoints", {}).items() if not k.startswith("_")}
    groups = {"robin-base": "robin_base", "robin-sft": "robin_sft", "robin-dpo": "robin_dpo", "robin-grpo": "robin_grpo"}
    sp = json.load(open(os.path.join(C.RUNS, "splits.json")))
    for c in ck:
        dev = "cuda" if gpu else "cpu"
        m = C.load(c, dev)
        check(sum(p.numel() for p in m.parameters()) == N["ladder"]["robin"]["params"], f"{c} parameter count")
        check(sha_state(m) == N[groups[c]]["weights_sha256"], f"{c} weights sha256")
        # rates from the saved samples
        rows = [json.loads(l) for l in open(os.path.join(C.DATA, f"samples_{c}.jsonl"))]
        sc = [C.word_score(sp["heldout_words"][r["prompt"]], r["text"]) for r in rows]
        check(round(sum(x[0] for x in sc) / len(sc), 4) == ck[c]["word_use"], f"{c} word_use from samples")
        check(round(sum(x[1] for x in sc) / len(sc), 4) == ck[c]["all_three"], f"{c} all_three from samples")
        if gpu:
            C.set_deterministic()
            hl = C.heldout_loss(m)
            check(abs(hl - ck[c]["heldout_loss"]) < 1e-5, f"{c} held-out loss {hl:.5f} vs {ck[c]['heldout_loss']}")
            l0 = C.sample(m, [C.prompt_ids(["dog", "ball", "happy"])] * 3, temperature=0.8, seeds=[0, 1, 2])
            check([C.story_of(x) for x in l0] == ck[c]["lesson0"], f"{c} lesson-0 samples regenerate identically")
        print("checked", c, flush=True)
        del m
    try:
        r = subprocess.run(["node", os.path.join(C.HERE, "check_draw.mjs")], capture_output=True, text=True)
        print(r.stdout.strip())
        check(r.returncode == 0, "check_draw.mjs")
    except FileNotFoundError:
        print("node not found: check_draw.mjs skipped")
    print(("FAIL" if bad else "OK") + f": {n} checks, {len(bad)} mismatches")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main("--no-gpu" not in sys.argv)
