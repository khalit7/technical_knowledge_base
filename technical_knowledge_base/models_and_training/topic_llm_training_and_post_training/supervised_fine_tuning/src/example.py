"""example.py: the training-pool example the page shows token by token (sections 2 and 3), with its loss mask.
Rule: the first example of the training pool (in the order of runs/splits.json) whose chat example has the median
length of the pool (190 tokens). Writes out/example.json. CPU only:  $P example.py"""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.normpath(os.path.join(HERE, "../../src/world")))
import common as C  # noqa: E402
import sft as S  # noqa: E402

pool = S.load_pool()
ex = [C.chat_example(e["words"], e["story"]) for e in pool]
lens = sorted(len(s) for s, _ in ex)
med = lens[len(lens) // 2]
sp = json.load(open(os.path.join(C.RUNS, "splits.json")))
order = {i: k for k, i in enumerate(sp["train"])}
j = min((k for k in range(len(pool)) if len(ex[k][0]) == med), key=lambda k: order[pool[k]["i"]])
ids, mask = ex[j]
piece = lambda i: C.CHAT_NAMES.get(i, "<|endoftext|>" if i == C.EOT else C.tokenizer().decode([i]))
toks = [{"t": piece(i), "id": i} for i in ids]
graded = [0] + mask            # graded[k]: is token k a graded target (predicted from the tokens before it)?
out = {"words": pool[j]["words"], "story": pool[j]["story"], "n_tokens": len(ids), "median": med,
       "prompt_tokens": mask.count(0) + 1, "graded_targets": sum(mask), "masked_targets": mask.count(0),
       "tokens": toks, "graded": graded, "used": C.words_used(pool[j]["words"], pool[j]["story"])}
json.dump(out, open(os.path.join(HERE, "out/example.json"), "w"), indent=1, ensure_ascii=False)
print(pool[j]["words"], len(ids), out["prompt_tokens"], out["graded_targets"], pool[j]["story"][:300])
