"""Draft src/ledger.json from lesson 16's ledger: the units of its Advanced sections A7 to A9 and of the lab, with keys found on this page (run once, 2026-12-22).
usage (repo root): python3 <page>/src/make_ledger.py"""
import json, os, sys
sys.path.insert(0, 'html_utils'); sys.dont_write_bytecode = True
import ledger as L
M = 'engineering_foundations/topic_math/'; ME = M + 'is_the_improvement_real_tests_and_power'; U = json.load(open(f'technical_knowledge_base/{M}statistics/src/ledger.json')); here = L.norm(L.visible(ME))
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'rekey.json'); REKEY = json.load(open(R)) if os.path.exists(R) else {}
out, miss = [], []
for u in U:
    n = str(u.get('note', ''))
    if 'leaves for lesson 17' not in n and 'lab tab' not in n: continue
    v = dict(u); v.update(REKEY.get(str(u['id']), {})); v['note'] = "from lesson 16's page (A7 to A9, lab)"
    out.append(v)
    if v['label'] != 'fat' and L.norm(v['key']) not in here: miss.append(u)
json.dump(out, open(f'technical_knowledge_base/{ME}/src/ledger.json', 'w'), indent=1, ensure_ascii=False)
print(len(out), 'units'); [print(u['id'], u['label'], '|', u['key'], '|', u['text'][:200]) for u in miss]
