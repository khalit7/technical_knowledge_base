"""wren answers out/prompts.json (greedy, bfloat16, batches of 24 in the file's order). GPU, a few minutes, card 1 under the lock gpu1; the card must be empty.
  CUDA_VISIBLE_DEVICES=1 HF_HUB_OFFLINE=1 OMP_NUM_THREADS=4 nice -n 15 python -B answers.py      writes out/answers.json: one answer per prompt, word for word"""
import json, os, sys, time
os.chdir(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, '../../../src/world')
import torch, ragw as W
torch.set_num_threads(4); P = json.load(open('out/prompts.json'))['prompts']; w = W.Wren(); out = []; t = time.time(); B = 24
for i in range(0, len(P), B):
    m = [([{'role': 'system', 'content': p['system']}] if p['system'] else []) + [{'role': 'user', 'content': p['user']}] for p in P[i:i + B]]
    x = w.tok([w.tok.apply_chat_template(c, add_generation_prompt=True, tokenize=False) for c in m], return_tensors='pt', padding=True).to('cuda')
    with torch.no_grad(): y = w.m.generate(**x, max_new_tokens=200, do_sample=False, temperature=None, top_p=None, top_k=None, pad_token_id=w.tok.pad_token_id)
    out += [w.tok.decode(r[x['input_ids'].shape[1]:], skip_special_tokens=True).strip() for r in y]
    if i // B % 10 == 0: print(len(out), 'of', len(P), round(time.time() - t), 's', flush=True)
assert len(out) == len(P) and all(out); json.dump({'model': W.GENERATOR, 'dtype': 'bfloat16', 'batch': B, 'answers': out}, open('out/answers.json', 'w'), indent=0, ensure_ascii=False); print('done', len(out), round(time.time() - t), 's')
