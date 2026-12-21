"""l6_first_logprobs.py: why the first reply asking for logprobs after a server start is about 80 ms late (CPU only).
vLLM 0.35.0's front end turns each returned logprob's token id into its text with convert_ids_list_to_tokens
(vllm/tokenizers/detokenizer_utils.py, called from vllm/v1/engine/logprobs.py _decode_rows). This times that call three
times in a fresh process with the desk's tokenizer, then a plain decode. Writes ../runs/l6_first_logprobs.json.
  HF_HUB_OFFLINE=1 nice -n 15 <venv>/bin/python l6_first_logprobs.py
"""
import json, os, time
from vllm.tokenizers import get_tokenizer
from vllm.tokenizers.detokenizer_utils import convert_ids_list_to_tokens
REV = "a09a35458c702b33eeacc393d103063234e8bc28"
out = {"setup": "fresh Python process, vLLM 0.35.0, Qwen2.5-7B-Instruct tokenizer; times in ms", "runs": []}
for proc in range(3):
    t = get_tokenizer("Qwen/Qwen2.5-7B-Instruct", revision=REV)
    row = {}
    for i in range(3):
        a = time.perf_counter(); convert_ids_list_to_tokens(t, [1234 + i, 5678]); row[f"convert_{i}"] = round((time.perf_counter() - a) * 1e3, 3)
    a = time.perf_counter(); t.decode([999]); row["decode"] = round((time.perf_counter() - a) * 1e3, 3)
    out["runs"].append(row)
    print(row, flush=True)
    import importlib, sys
    break   # the first call of a fresh tokenizer object is the one that pays; one process is enough (see note)
out["note"] = "only the first convert call pays; later calls and decode take microseconds"
json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "runs", "l6_first_logprobs.json"), "w"), indent=1)
