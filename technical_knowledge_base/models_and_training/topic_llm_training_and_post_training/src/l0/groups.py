"""groups.py: lesson 0's "why this order" measurement (section 6 of the Reading tab).

For each checkpoint, sample a group of 16 answers at temperature 1.0 (GRPO's setting, grpo.py) for each of the first
200 prompts of GRPO's own seeded order of the training pool, reward each answer 1 if it uses all three words
(common.word_score, the GRPO reward), and count the groups: all 0, all 1, or mixed. Only a mixed group gives GRPO a
non-zero advantage, so the mixed share says how much of a batch could teach anything.

  cd src/world && sh gpu.sh l0 $P ../l0/groups.py      (P = the world's venv python; about a minute on one 5090)
Writes ../l0/groups.json. Deterministic at a fixed seed on this machine and torch version (the world's README).
"""
import json, os, random, sys, time
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "world"))
import torch
import common as C
from sft import load_pool

G, N, SEED = 16, 200, 0
CKS = ["robin-base", "robin-sft", "robin-dpo", "robin-grpo"]
EXAMPLE_CK = "robin-dpo"


def main():
    C.set_deterministic()
    pool = load_pool()
    rng = random.Random(SEED)
    order = list(range(len(pool))); rng.shuffle(order)          # grpo.py's order (seed 0)
    ex = [pool[order[j]] for j in range(N)]
    prompts = [C.prompt_ids(e["words"]) for e in ex for _ in range(G)]
    seeds = list(range(len(prompts)))                            # one stream per answer: independent of batching
    out = {"_about": __doc__.strip().splitlines()[0], "group": G, "prompts": N, "temperature": 1.0, "seed_rule": "answer k has seed k",
           "checkpoints": {}}
    with torch.inference_mode():
        for ck in CKS:
            t0 = time.time()
            m = C.load(ck, "cuda")
            outs = C.sample(m, prompts, temperature=1.0, seeds=seeds)
            r = [float(C.word_score(ex[k // G]["words"], C.story_of(o))[1]) for k, o in enumerate(outs)]
            groups = [r[i * G:(i + 1) * G] for i in range(N)]
            s = [sum(g) for g in groups]
            row = {"all_three_rate": round(sum(r) / len(r), 4),
                   "groups_all_0": sum(1 for x in s if x == 0), "groups_all_1": sum(1 for x in s if x == G),
                   "groups_mixed": sum(1 for x in s if 0 < x < G), "answers": len(r),
                   "successes_per_group": [int(x) for x in s]}
            if ck == EXAMPLE_CK:                                     # the figure's group: the first prompt of GRPO's order
                out["example"] = {"checkpoint": ck, "words": ex[0]["words"], "rewards": [int(x) for x in groups[0]],
                                  "texts": [C.story_of(o) for o in outs[:G]]}
            out["checkpoints"][ck] = row
            print(ck, {k: v for k, v in row.items() if k != "successes_per_group"}, f"{time.time() - t0:.0f}s", flush=True)
            del m; torch.cuda.empty_cache()
    json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "groups.json"), "w"), indent=1)


if __name__ == "__main__":
    main()
