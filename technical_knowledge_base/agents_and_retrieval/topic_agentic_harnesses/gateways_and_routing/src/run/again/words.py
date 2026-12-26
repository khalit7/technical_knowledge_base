"""A router that reads words: LiteLLM's complexity router (rules only, no model) on every request of the long try. usage: python words.py /out/words.json"""
import importlib.metadata as md, json, sys
from unittest.mock import MagicMock
from litellm.router_strategy.complexity_router.complexity_router import ComplexityRouter
sys.argv, O = sys.argv[:1], sys.argv[1]
r = ComplexityRouter(model_name="auto", litellm_router_instance=MagicMock(), complexity_router_config={"tiers": {"SIMPLE": "cheap", "MEDIUM": "cheap", "COMPLEX": "strong", "REASONING": "strong"}})
import glob, os
def ask(p): return json.loads(open(p).readline())["messages"][1]["content"]
def tier(text): t, s, why = r.classify(text); return [getattr(t, "value", str(t)), round(s, 3), why]
tasks = {os.path.basename(p)[:-8]: tier(ask(p)) for p in sorted(glob.glob("/rec/*_1.jsonl"))}
extra = {w: tier(w) for w in ("continue", "The tests fail again. Please try once more.", "Thanks, all tests pass.")}
json.dump({"litellm": md.version("litellm"), "long try": tasks["hour-totals"], "tasks": tasks, "short messages": extra}, open(O, "w"), indent=1)
from collections import Counter; print(Counter(v[0] for v in tasks.values()), tasks["hour-totals"], extra)
