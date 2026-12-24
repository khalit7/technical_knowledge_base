"""Step 3. wren's model answers every question from the page's text as each reader wrote it, from the perfect text, and from the three pages a word search finds.
Greedy, bfloat16, vLLM. Writes answers.json {condition: {question id: {answer, prompt_tokens, pages}}}. GPU. Usage: CUDA_VISIBLE_DEVICES=1 <vllm python> -B answers.py [dev|one|searched]: 'one' reads the right page, 'searched' the three pages found; each saves after every condition and goes on where it stopped."""
import os, sys
os.environ.setdefault('HF_HUB_OFFLINE', '1'); os.environ.setdefault('OMP_NUM_THREADS', '4')
from vllm import LLM, SamplingParams
from common import *
GEN = ('Qwen/Qwen2.5-7B-Instruct', 'a09a35458c702b33eeacc393d103063234e8bc28'); MAXT = 30000; TOK = None; CUT = set()
def prompt(q, texts):
    """The page (or the three pages) and the question. What does not fit into the model (30,000 tokens for all pages together) is cut off at the end of a page."""
    def fit(t):
        if len(t) < 9000: return t
        i = TOK(t, add_special_tokens=False, return_offsets_mapping=True)['offset_mapping']; lim = MAXT // len(texts)
        if len(i) <= lim: return t
        CUT.add(hash(t)); return t[:i[lim][0]]
    n = 'page' if len(texts) == 1 else 'pages'; body = '\n\n'.join((f'page {i}:\n' if len(texts) > 1 else '') + fit(t) for i, t in enumerate(texts, 1))
    return f'Answer the question from the {n} below. Give only the value, exactly as it stands on the page. If it is not there, answer "Not found".\n\nQuestion: {q}\n\nThe {n}:\n{body}'
if __name__ == '__main__':
    dev = sys.argv[1:] == ['dev']; part = sys.argv[1] if len(sys.argv) > 1 else 'one'; P = [p for p in load('pages.json') if p['set'] == ('dev' if dev else 'test')]; T = {('truth', ''): {p['id']: p['truth'] for p in P}, ('truth html', ''): {p['id']: p['truth_html'] for p in P}}
    for r in READERS:
        for v in VERSIONS:
            f = f'read/{r}_{v}{"_dev" if dev and r in ("lighton", "qwen") else ""}.json'
            if os.path.exists(path(f)): x = load(f); T[(r, v)] = {p['id']: x[p['id']]['text'] for p in P}
    jobs = [(f'{r} {v}'.strip(), p['id'], q, [t[p['id']]]) for (r, v), t in T.items() for p in P for q in p['questions']]
    if part == 'searched':
        s = load('search.json')
        jobs = [(f'{k}, searched', None, q, [T[tuple(k.split(' ', 1)) if ' ' in k else (k, '')][i] for i in s[k][q['id']][:3]]) for k in s if '+' not in k for p in P for q in p['questions']]
    m = LLM(GEN[0], revision=GEN[1], dtype='bfloat16', max_model_len=32768, gpu_memory_utilization=.85, enable_prefix_caching=True, seed=0, attention_backend='TRITON_ATTN')
    TOK = m.get_tokenizer(); sp = SamplingParams(temperature=0, max_tokens=40); f = f'answers_{part}.json'; out = load(f) if os.path.exists(path(f)) else {}; V = {q['id']: q['value'] for p in P for q in p['questions']}
    for k in dict.fromkeys(j[0] for j in jobs):
        if k in out: continue
        J = [j for j in jobs if j[0] == k]; r = m.chat([[{'role': 'user', 'content': prompt(q['question'], t)}] for _, _, q, t in J], sp, use_tqdm=False)
        a = out[k] = {j[2]['id']: {'answer': x.outputs[0].text.strip(), 'prompt_tokens': len(x.prompt_token_ids)} for j, x in zip(J, r)}; save(f, out); print(k, sum(numbers(a[i]['answer']) == numbers(V[i]) for i in a), 'of', len(a), 'texts cut so far', len(CUT), flush=True)
