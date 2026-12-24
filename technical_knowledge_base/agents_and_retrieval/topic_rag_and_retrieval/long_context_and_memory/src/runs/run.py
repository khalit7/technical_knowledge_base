"""Answers the jobs of ~/kb_data/rag/l16/jobs/<name>.jsonl with wren (Qwen2.5-7B-Instruct, bfloat16, greedy) in vLLM; prompts that start alike share their stored beginning.
Kept in answers/<name>.json {key: {'answer', 'tokens', 'end'}} after every slice; keys already there are skipped. GPU, card 1, under its lock (gpu.sh).
Usage: ~/kb_data/inference/venv_fast/bin/python -B run.py <minutes> <name> ..."""
import json, os, sys, time
BIG = os.path.expanduser('~/kb_data/rag/l16'); M = os.path.expanduser('~/.cache/huggingface/hub/models--Qwen--Qwen2.5-7B-Instruct/snapshots/a09a35458c702b33eeacc393d103063234e8bc28')
def main():
    from vllm import LLM, SamplingParams
    stop = time.time() + 60 * float(sys.argv[1]); llm = LLM(M, dtype='bfloat16', max_model_len=32768, gpu_memory_utilization=.93, enable_prefix_caching=True, max_num_seqs=64, max_num_batched_tokens=8192, seed=0); tok = llm.get_tokenizer()
    for name in sys.argv[2:]:
        J = [json.loads(l) for l in open(f'{BIG}/jobs/{name}.jsonl')]; p = f'{BIG}/answers/{name}.json'; out = json.load(open(p)) if os.path.exists(p) else {}
        J = sorted((j for j in J if j['key'] not in out), key=lambda j: j['prompt']); t0 = time.time(); done = 0; toks = 0; i = 0
        while i < len(J) and time.time() < stop:
            part, k = [], 0
            while i < len(J) and (not part or k + len(J[i]['prompt']) < 6_000_000) and len(part) < 1500: part.append(J[i]); k += len(J[i]['prompt']); i += 1
            ids = [tok.apply_chat_template([{'role': 'user', 'content': j['prompt']}], add_generation_prompt=True, tokenize=False) for j in part]
            r = llm.generate(ids, [SamplingParams(temperature=0, max_tokens=j['new']) for j in part], use_tqdm=False)
            for j, x in zip(part, r): out[j['key']] = {'answer': x.outputs[0].text.strip(), 'tokens': len(x.prompt_token_ids), 'end': x.outputs[0].finish_reason}; toks += len(x.prompt_token_ids)
            json.dump(out, open(p, 'w'), ensure_ascii=False); done += len(part); print(name, done, 'of', len(J), f'{toks / (time.time() - t0):.0f} prompt tokens a second', time.strftime('%T'), flush=True)
        print('LEFT' if i < len(J) else 'DONE', name, len(out), 'answers', flush=True)
if __name__ == '__main__': main()
