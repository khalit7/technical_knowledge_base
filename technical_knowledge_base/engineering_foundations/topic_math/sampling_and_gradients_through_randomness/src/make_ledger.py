"""Draft src/ledger.json from two ledgers: lesson 12's units of sections A10, A11 and Monte Carlo (ids kept), and the variational page's units of section 5
and its estimator lab (ids + 10000, because the two lists overlap). rekey.json holds new keys. usage (repo root): python3 -B <page>/src/make_ledger.py"""
import json, os, subprocess, sys
sys.path.insert(0, 'html_utils'); sys.dont_write_bytecode = True
import ledger as L
M = 'engineering_foundations/topic_math/'; KB = 'technical_knowledge_base/'; here = L.norm(L.visible(M + 'sampling_and_gradients_through_randomness'))
BEFORE = '41e530770'      # the last commit before the units moved here; since then those ledgers say 'owned' by this page
REKEY = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'rekey.json'))); out, miss = [], []
for src, add, want in (('probability', 0, lambda i: 407 <= i <= 432 or 441 <= i <= 471 or i in (562, 568, 569, 570, 580, 583, 591)), ('variational_inference_and_generative_models', 10000, lambda i: 176 <= i <= 209 or i in (12, 534, 539))):
    for u in json.loads(subprocess.check_output(['git', 'show', f'{BEFORE}:{KB}{M}{src}/src/ledger.json'])):
        if not want(u['id']): continue
        v = dict(u); v['id'] += add; v['source'] = M + src; v['where'] = ''; v.pop('note', None)
        if add and v['label'] == 'core': v['label'] = 'depth'      # they stand in the Advanced tab here
        v.update(REKEY.get(str(v['id']), {}))
        (out if v['label'] == 'fat' or v['label'].startswith('owned') or (v['key'] and L.norm(v['key']) in here) else miss).append(v)
json.dump(out + miss, open(KB + M + 'sampling_and_gradients_through_randomness/src/ledger.json', 'w'), indent=1, ensure_ascii=False)
print(len(out), 'found', len(miss), 'missing')
for u in miss: print(u['id'], u['label'], '|', u['key'][:90], '|', u['text'][:220])
