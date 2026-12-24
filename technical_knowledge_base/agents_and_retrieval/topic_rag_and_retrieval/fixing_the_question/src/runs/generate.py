"""Runs a file of prompts through wren's model (Qwen2.5-7B-Instruct, bfloat16) in vLLM, greedy unless a row says otherwise.
Run with ~/kb_data/inference/venv/bin/python on a free card. generate.py [--model 14b] <name> ...: <name>.prompts.jsonl -> <name>.answers.json ({key: text or [texts]}) and <name>.cost.json
A name that ends in "time": one request at a time, seconds and tokens written for each."""
import json, os, sys, time
BIG = os.path.expanduser('~/kb_data/rag/l12'); M = {'7b': ('Qwen--Qwen2.5-7B-Instruct', 'a09a35458c702b33eeacc393d103063234e8bc28'), '14b': ('Qwen--Qwen2.5-14B-Instruct', None)}
if __name__ == '__main__':
    from huggingface_hub.constants import HF_HUB_CACHE
    from vllm import LLM, SamplingParams
    a = sys.argv[1:]; size = a[1] if a[0] == '--model' else '7b'; names = a[2:] if a[0] == '--model' else a; repo, rev = M[size]; d = f'{HF_HUB_CACHE}/models--{repo}/snapshots/'; rev = rev or sorted(os.listdir(d))[0]; print(repo, rev)
    llm = LLM(d + rev, dtype='bfloat16', gpu_memory_utilization=.97 if size == '14b' else .8, max_model_len=1024 if size == '14b' else 16384, enable_prefix_caching=True, attention_backend='TRITON_ATTN', seed=0, **({'max_num_seqs': 32, 'enforce_eager': True} if size == '14b' else {}))
    sp = lambda r: SamplingParams(temperature=r.get('temperature', 0), n=r.get('n', 1), max_tokens=r['max'], seed=r.get('seed', 0) if r.get('temperature') else None)
    for name in names:
        rows = [json.loads(l) for l in open(f'{BIG}/{name}.prompts.jsonl')]; ch = [[{'role': 'user', 'content': r['prompt']}] for r in rows]; t = time.time()
        if name.endswith('time'):
            llm.chat(ch[:3], sp(rows[0]), use_tqdm=False); out, sec = [], []
            for c, r in zip(ch, rows): t0 = time.perf_counter(); out += llm.chat([c], sp(r), use_tqdm=False); sec.append(time.perf_counter() - t0)
            json.dump([{'key': r['key'], 'seconds': s, 'read': len(o.prompt_token_ids), 'written': len(o.outputs[0].token_ids)} for r, o, s in zip(rows, out, sec)], open(f'{BIG}/{name}.seconds.json', 'w'))
        else: out = llm.chat(ch, [sp(r) for r in rows], use_tqdm=False)
        json.dump({r['key']: [x.text.strip() for x in o.outputs] if r.get('n', 1) > 1 else o.outputs[0].text.strip() for r, o in zip(rows, out)}, open(f'{BIG}/{name}.answers.json', 'w'), ensure_ascii=False, indent=0)
        cost = dict(model=repo, prompts=len(rows), seconds=round(time.time() - t, 1), read=sum(len(o.prompt_token_ids) for o in out), written=sum(len(x.token_ids) for o in out for x in o.outputs), cut=sum(x.finish_reason == 'length' for o in out for x in o.outputs)); json.dump(cost, open(f'{BIG}/{name}.cost.json', 'w')); print(name, cost, flush=True)
