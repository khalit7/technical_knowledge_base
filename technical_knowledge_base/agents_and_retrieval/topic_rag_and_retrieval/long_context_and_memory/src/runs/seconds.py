"""Part T: one request at a time. Seconds to the first token and to the end of the answer for 3 abstracts, for a library of 80 read anew, and for the same 80 when their beginning is already stored.
Part C's prompts, one claim from each of 10 groups, and the claim of section 1. GPU, under a card's lock (SCRIPT=seconds.py gpu.sh 5). Writes out/seconds.json"""
import json, os, statistics as st, time
BIG = os.path.expanduser('~/kb_data/rag/l16'); M = os.path.expanduser('~/.cache/huggingface/hub/models--Qwen--Qwen2.5-7B-Instruct/snapshots/a09a35458c702b33eeacc393d103063234e8bc28')
EX = '873'
def main():
    from vllm import LLM, SamplingParams
    J = {}
    for l in open(f'{BIG}/jobs/C.jsonl'):
        j = json.loads(l); q, n, h = j['key'].split('|')
        if n == '80': J.setdefault(q, {})[h] = j['prompt']
    groups = {}
    for q, p in J.items(): groups.setdefault(p['everything'].split('\n\nIs the following')[0], []).append(q)
    picks = [(g[0], g[1]) for g in groups.values()][:11]                       # two claims of one library: the first stores the beginning, the second reuses it
    llm = LLM(M, dtype='bfloat16', max_model_len=32768, gpu_memory_utilization=.9, enable_prefix_caching=True, seed=0); tok = llm.get_tokenizer(); one, full = SamplingParams(temperature=0, max_tokens=1), SamplingParams(temperature=0, max_tokens=120)
    say = lambda p: tok.apply_chat_template([{'role': 'user', 'content': p}], add_generation_prompt=True, tokenize=False)
    def go(p, sp): t = time.perf_counter(); r = llm.generate([say(p)], sp, use_tqdm=False)[0]; return time.perf_counter() - t, len(r.prompt_token_ids), len(r.outputs[0].token_ids), r.num_cached_tokens
    rows = []
    for a, b in picks:
        row = {'claims': [a, b]}
        for name, p in (('3', J[a]['search']), ('80 anew', J[a]['everything']), ('80 stored', J[b]['everything'])):
            if name != '80 stored': llm.reset_prefix_cache()
            f = go(p, one)
            if name != '80 stored': llm.reset_prefix_cache(); e = go(p, full)
            else: llm.reset_prefix_cache(); go(J[a]['everything'], one); e = go(p, full)
            row[name] = {'first': round(f[0], 3), 'end': round(e[0], 3), 'tokens': f[1], 'written': e[2], 'reused': f[3]}
        rows.append(row); print(row, flush=True)
    q = EX; ex = {}                                                              # the claim of section 1: each way five times, anew
    for n, h in (('search', 'search'), ('everything', 'everything')):
        e = []
        for _ in range(5): llm.reset_prefix_cache(); e.append(go(J[q][h], full))
        ex[n] = {'end': round(st.median(x[0] for x in e), 3), 'low': round(min(x[0] for x in e), 3), 'high': round(max(x[0] for x in e), 3), 'tokens': e[0][1], 'written': e[0][2]}
    print(ex, flush=True)
    rows = rows[1:]                                                             # the first is a warm-up
    med = {n: {k: round(st.median(r[n][k] for r in rows), 3) for k in ('first', 'end', 'tokens', 'written', 'reused')} for n in ('3', '80 anew', '80 stored')}
    json.dump({'claim on the page': EX, 'on the page': ex, 'median of 10': med, 'rows': rows, 'machine': 'RTX 5090, vLLM 0.35.0, Qwen2.5-7B-Instruct, bfloat16, one request at a time'}, open('../out/seconds.json', 'w'), indent=1); print(med)
if __name__ == '__main__': main()
