"""Draft src/ledger.json from lesson 10's ledger: the units of its A5, A6, A8 and A9 (253-306, 323-403) and the rows about them in A1 and A12,
with the keys found on this page. usage (repo root): python3 <page>/src/make_ledger.py"""
import json, os, sys
sys.path.insert(0, 'html_utils'); sys.dont_write_bytecode = True
import ledger as L
M = 'engineering_foundations/topic_math/'; ME = M + 'convexity_constraints_and_second_order_methods'; H = os.path.dirname(os.path.abspath(__file__))
U = json.load(open(f'technical_knowledge_base/{M}calculus_and_optimisation/src/ledger.json')); here = L.norm(L.visible(ME)); R = json.load(open(H + '/rekey.json')) if os.path.exists(H + '/rekey.json') else {}
out, miss = [], []
for u in U:
    i = u['id']
    if not (253 <= i <= 306 or 323 <= i <= 403 or str(i) in R): continue
    if R.get(str(i)) == 'drop': continue
    v = dict(u); v.update(R.get(str(i)) or {}); v['where'] = ''; v['note'] = "from lesson 10's page (A5, A6, A8, A9 and the rows about them)"
    ok = v['label'] == 'fat' or v['label'].startswith('owned') or (v['key'] and L.norm(v['key']) in here); (out if ok else miss).append(v)
json.dump(out, open(H + '/ledger.json', 'w'), indent=1, ensure_ascii=False); print(len(out), 'kept')
for u in miss: print('MISSING', u['id'], u['label'], '|', u['section'][:30], '|', u['key'], '|', u['text'][:200])
