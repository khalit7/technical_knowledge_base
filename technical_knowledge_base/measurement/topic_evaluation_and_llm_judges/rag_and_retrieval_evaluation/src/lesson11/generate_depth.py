"""Lesson 11, step 3: depth and position, with wren's generator (Qwen2.5-7B-Instruct, bfloat16, greedy, generate.py's prompt).
- depth: every claim (300) answered from BM25's top k for k = 1, 5 and 10 (k = 3 is generate.py's run); the prompt says
  "the following k passages".
- position: each of the 188 claims with evidence, answered from three passages: its first labelled abstract and BM25's two
  highest-ranked abstracts that are not labelled for it, with the labelled abstract placed first, second or third.
GPU card 1 under the "gpu1" lock. Writes $L11/gen/7b_depth.json: {claim id: {"k1"|"k5"|"k10"|"pos1"|"pos2"|"pos3": {ids, answer}}}.
Usage: CUDA_VISIBLE_DEVICES=1 ~/kb_data/inference/venv/bin/python generate_depth.py"""
import json, os, sys, time, glob, torch
from transformers import AutoTokenizer, AutoModelForCausalLM
L11 = os.path.expanduser(os.environ.get('L11', '~/kb_data/evaluation/l11'))
B = f'{L11}/data/beir/scifact'
MODEL = 'Qwen/Qwen2.5-7B-Instruct'
C = {d['_id']: d for d in map(json.loads, open(f'{B}/corpus.jsonl'))}
Q = {q['_id']: q['text'] for q in map(json.loads, open(f'{B}/queries.jsonl'))}
qrels = {}
for i, l in enumerate(open(f'{B}/qrels/test.tsv')):
    if i: a, b, s = l.rstrip('\n').split('\t'); qrels.setdefault(a, []).append(b)
claims = {str(x['id']): x for x in map(json.loads, open(f'{L11}/data/rel/data/claims_dev.jsonl'))}
R = json.load(open(f'{L11}/runs/scifact_runs.json'))
WORD = {1: 'one passage', 3: 'three passages', 5: 'five passages', 10: 'ten passages'}
def prompt(claim, ids):
    ctx = '\n\n'.join(f'passage {i+1}: {C[d]["title"]}. {C[d]["text"]}' for i, d in enumerate(ids))
    return ('Is the following scientific claim supported or contradicted by the passages?\n' + 'Claim: ' + claim +
            '\nAnswer in one or two sentences, starting with "Supported", "Contradicted" or "Unable to answer based on given passages", and name the passage you rely on.' +
            f'\nBear in mind that your response should be strictly based on the following {WORD[len(ids)]}:\n' + ctx)
jobs = []
for q in R['qids']:
    for k in (1, 5, 10): jobs.append((q, f'k{k}', R['runs']['bm25'][q][:k]))
    if claims[q]['evidence']:
        gold = qrels[q][0]; dis = [d for d in R['runs']['bm25'][q] if d not in qrels[q]][:2]
        for p in range(3):
            ids = dis[:]; ids.insert(p, gold); jobs.append((q, f'pos{p+1}', ids))
snap = sorted(glob.glob(os.path.expanduser(f'~/.cache/huggingface/hub/models--{MODEL.replace("/", "--")}/snapshots/*/config.json')))
PATH = os.path.dirname(snap[0]) if snap else MODEL
tok = AutoTokenizer.from_pretrained(PATH); tok.padding_side = 'left'
m = AutoModelForCausalLM.from_pretrained(PATH, dtype=torch.bfloat16).to('cuda').eval()
jobs.sort(key=lambda j: len(j[2]))   # similar lengths batch together
out = {}; t0 = time.time(); i = 0
while i < len(jobs):
    bs = 16 if len(jobs[i][2]) <= 3 else (6 if len(jobs[i][2]) <= 5 else 3)
    batch = jobs[i:i + bs]; i += len(batch)
    texts = [tok.apply_chat_template([{'role': 'user', 'content': prompt(Q[q], ids)}], add_generation_prompt=True, tokenize=False) for q, _, ids in batch]
    x = tok(texts, return_tensors='pt', padding=True).to('cuda')
    with torch.no_grad():
        y = m.generate(**x, max_new_tokens=200, do_sample=False, temperature=None, top_p=None, top_k=None, pad_token_id=tok.pad_token_id)
    for j, (q, name, ids) in enumerate(batch):
        out.setdefault(q, {})[name] = {'ids': ids, 'answer': tok.decode(y[j, x['input_ids'].shape[1]:], skip_special_tokens=True).strip()}
    print(i, len(jobs), round(time.time() - t0), flush=True)
json.dump({'model': MODEL, 'dtype': 'bfloat16', 'answers': out}, open(f'{L11}/gen/7b_depth.json', 'w'))
