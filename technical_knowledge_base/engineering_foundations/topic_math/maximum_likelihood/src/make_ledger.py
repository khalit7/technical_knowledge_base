"""Draft src/ledger.json from lesson 12's ledger: the units of its Advanced sections A6 to A9, with the keys found on this page (run once, 2026-12-22).
usage (repo root): python3 <page>/src/make_ledger.py"""
import json, os, sys
sys.path.insert(0, 'html_utils'); sys.dont_write_bytecode = True
import ledger as L
M = 'engineering_foundations/topic_math/'; U = json.load(open(f'technical_knowledge_base/{M}probability/src/ledger.json')); here = L.norm(L.visible(M + 'maximum_likelihood'))
REKEY = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'rekey.json')))
out, miss = [], []
for u in U:
    s, i = u['section'], u['id']
    if not (216 <= i <= 406 or 499 <= i <= 514 or 407 <= i <= 441 or 571 <= i <= 591): continue
    v = dict(u); v.pop('note', None); r = REKEY.get(str(i))
    if r == 'drop': continue
    if r: v.update(r)
    if v['label'] == 'fat' or v['label'].startswith('owned') or (v['key'] and L.norm(v['key']) in here): v['where'] = ''; v['note'] = "from lesson 12's page (A6 to A9)"; out.append(v)
    else: miss.append(u)
json.dump(out, open(f'technical_knowledge_base/{M}maximum_likelihood/src/ledger.json', 'w'), indent=1, ensure_ascii=False)
print(len(out), 'kept')
for u in miss: print(u['id'], u['label'], '|', u['section'][:30], '|', u['key'], '|', u['text'][:110])
