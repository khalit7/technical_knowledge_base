"""Answers the prompts of a file with wren's model (Qwen2.5-7B-Instruct, bfloat16, greedy) in vLLM, which computes a shared beginning once and keeps it.
Run with ~/kb_data/inference/venv/bin/python on a free card. generate.py <name>: <name>.prompts.jsonl to <name>.answers.json and <name>.cost.json"""
import json, os, sys, time
BIG = os.path.expanduser('~/kb_data/rag/l11'); name = sys.argv[1]
if __name__ == '__main__':
    from huggingface_hub.constants import HF_HUB_CACHE
    from vllm import LLM, SamplingParams
    rows = [json.loads(l) for l in open(f'{BIG}/{name}.prompts.jsonl')]
    llm = LLM(HF_HUB_CACHE + '/models--Qwen--Qwen2.5-7B-Instruct/snapshots/a09a35458c702b33eeacc393d103063234e8bc28', dtype='bfloat16', gpu_memory_utilization=.85, max_model_len=32768, enable_prefix_caching=True, attention_backend='TRITON_ATTN', seed=0)
    t = time.time(); out = llm.chat([[{'role': 'user', 'content': r['prompt']}] for r in rows], [SamplingParams(temperature=0, max_tokens=r['max']) for r in rows]); s = time.time() - t
    json.dump({r['key']: o.outputs[0].text.strip() for r, o in zip(rows, out)}, open(f'{BIG}/{name}.answers.json', 'w'), ensure_ascii=False, indent=0)
    cost = dict(prompts=len(rows), seconds=round(s), prompt_tokens=sum(len(o.prompt_token_ids) for o in out), from_the_cache=sum(o.num_cached_tokens or 0 for o in out), written=sum(len(o.outputs[0].token_ids) for o in out)); json.dump(cost, open(f'{BIG}/{name}.cost.json', 'w')); print(cost)
