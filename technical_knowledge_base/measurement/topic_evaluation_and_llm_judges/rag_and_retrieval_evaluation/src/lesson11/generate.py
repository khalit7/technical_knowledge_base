"""Lesson 11, step 2: wren's generator. Every SciFact test claim (300) is answered from four contexts: the top 3 of BM25,
of the dense run and of the hybrid (retrieve.py), and the oracle context (the claim's labelled abstracts only, at most 3).
The prompt is the old page's (gen_case.py): RAGTruth's QA instruction adapted to claims. Greedy decoding, so a rerun on
the same machine and precision gives the same answers.
Generators: Qwen/Qwen2.5-1.5B-Instruct in float32 (the old page's case 54 model and precision) and Qwen/Qwen2.5-7B-Instruct
in bfloat16, both from the local Hugging Face cache, on GPU card 1 under the "gpu1" lock (CUDA_VISIBLE_DEVICES=1).
Writes $L11/gen/<model>.json: {claim id: {context name: {ids, answer, prompt_tokens}}}.
Usage: CUDA_VISIBLE_DEVICES=1 ~/kb_data/inference/venv/bin/python generate.py <1.5b|7b>"""
import json, os, sys, time, torch
from transformers import AutoTokenizer, AutoModelForCausalLM
L11 = os.path.expanduser(os.environ.get('L11', '~/kb_data/evaluation/l11'))
B = f'{L11}/data/beir/scifact'
which = sys.argv[1]
MODEL, DT = {'1.5b': ('Qwen/Qwen2.5-1.5B-Instruct', torch.float32), '7b': ('Qwen/Qwen2.5-7B-Instruct', torch.bfloat16)}[which]
C = {}
for l in open(f'{B}/corpus.jsonl'):
    d = json.loads(l); C[d['_id']] = d
Q = {}
for l in open(f'{B}/queries.jsonl'):
    q = json.loads(l); Q[q['_id']] = q['text']
qrels = {}
for i, l in enumerate(open(f'{B}/qrels/test.tsv')):
    if i: a, b, s = l.rstrip('\n').split('\t'); qrels.setdefault(a, []).append(b)
R = json.load(open(f'{L11}/runs/scifact_runs.json'))
def prompt(claim, ids):
    ctx = '\n\n'.join(f'passage {i+1}: {C[d]["title"]}. {C[d]["text"]}' for i, d in enumerate(ids))
    return ('Is the following scientific claim supported or contradicted by the passages?\n' + 'Claim: ' + claim +
            '\nAnswer in one or two sentences, starting with "Supported", "Contradicted" or "Unable to answer based on given passages", and name the passage you rely on.' +
            '\nBear in mind that your response should be strictly based on the following three passages:\n' + ctx)
jobs = []
for q in R['qids']:
    for name in ('bm25', 'dense', 'hybrid'): jobs.append((q, name, R['runs'][name][q][:3]))
    jobs.append((q, 'oracle', qrels[q][:3]))
import glob
snap = sorted(glob.glob(os.path.expanduser(f'~/.cache/huggingface/hub/models--{MODEL.replace("/", "--")}/snapshots/*/config.json')))
PATH = os.path.dirname(snap[0]) if snap else MODEL   # the cached snapshot (the 1.5B cache has no refs/main to resolve the name offline)
tok = AutoTokenizer.from_pretrained(PATH); tok.padding_side = 'left'
m = AutoModelForCausalLM.from_pretrained(PATH, dtype=DT).to('cuda').eval()
out = {}; t0 = time.time(); BS = 16 if which == '1.5b' else 24
for i in range(0, len(jobs), BS):
    batch = jobs[i:i + BS]
    texts = [tok.apply_chat_template([{'role': 'user', 'content': prompt(Q[q], ids)}], add_generation_prompt=True, tokenize=False) for q, _, ids in batch]
    x = tok(texts, return_tensors='pt', padding=True).to('cuda')
    with torch.no_grad():
        y = m.generate(**x, max_new_tokens=200, do_sample=False, temperature=None, top_p=None, top_k=None, pad_token_id=tok.pad_token_id)
    for j, (q, name, ids) in enumerate(batch):
        ans = tok.decode(y[j, x['input_ids'].shape[1]:], skip_special_tokens=True).strip()
        out.setdefault(q, {})[name] = {'ids': ids, 'answer': ans, 'prompt_tokens': int(x['attention_mask'][j].sum())}
    print(i + len(batch), len(jobs), round(time.time() - t0), flush=True)
os.makedirs(f'{L11}/gen', exist_ok=True)
json.dump({'model': MODEL, 'dtype': str(DT), 'answers': out}, open(f'{L11}/gen/{which}.json', 'w'))
print('54 bm25:', out['54']['bm25']['answer'][:300]); print('54 hybrid:', out['54']['hybrid']['answer'][:300])
