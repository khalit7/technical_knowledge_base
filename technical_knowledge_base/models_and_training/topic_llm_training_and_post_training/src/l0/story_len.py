"""Mean lengths of the SFT examples (train pool plus held-out): whole example, graded answer (story plus <|end|>), prompt.
Run from src/world:  python -B ../l0/story_len.py   (writes ../l0/story_len.json)"""
import json, os, sys, statistics as S
sys.path.insert(0, os.getcwd())
import common as C
sp = json.load(open(os.path.join(C.RUNS, "splits.json")))
keep = set(sp["train"]) | set(sp["heldout"])
ex = [e for e in map(json.loads, open(os.path.join(C.DATA, "instruct.jsonl"))) if e["i"] in keep]
ans = [sum(C.chat_example(e["words"], e["story"])[1]) for e in ex]
whole = [e["n_tokens"] for e in ex]
out = {"examples": len(ex), "whole_example_mean": round(S.mean(whole), 2), "answer_mean": round(S.mean(ans), 2),
       "prompt_mean": round(S.mean(whole) - S.mean(ans), 2),
       "train_heldout_overlap": len(set(sp["train"]) & set(sp["heldout"]))}
json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "story_len.json"), "w"), indent=1)
print(out)
