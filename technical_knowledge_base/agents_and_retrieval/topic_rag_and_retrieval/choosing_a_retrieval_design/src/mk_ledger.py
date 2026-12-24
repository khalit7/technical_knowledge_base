"""Ledger of what this page takes over. Units come from the root's ledger (id kept as root_id): those whose text stood on the root only in its Advanced or Tool map tab, now here.
Run once at the move: python3 -B mk_ledger.py   writes ledger.json and review/root_units.json (the root units to re-key to this page)."""
import json, os, sys
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, f'{H}/../../../../../html_utils'); import ledger as L
import re
ROOT = 'agents_and_retrieval/topic_rag_and_retrieval'; ME = ROOT + '/choosing_a_retrieval_design'
root = L.visible(ROOT); me = L.norm(L.visible(ME)); i, j, k = root.index('id="t-adv"'), root.index('id="t-map"'), root.index('id="t-more"')
stay = L.norm(root[:i] + root[k:])   # the root without its two old tabs (the child cards A8 go with them)
units = json.load(open(f'{H}/../../src/ledger.json')); mine, lost = [], []
for u in units:
    if u['label'] == 'fat' or u['label'].startswith('owned:') or u.get('where') or not u.get('key'): continue
    if u['id'] == 641: u['key'] = 'against beir and mteb, is in src/data/readme.md of the topic'   # the sentence names the root now
    key = L.norm(u['key'])
    if key in stay: continue
    (mine if key in me else lost).append(u)
others = {}   # units of other pages' ledgers that point at the root and are found only in the two moved tabs
KB = L.KB
for f in sorted(KB.glob('**/src/ledger.json')):
    page = str(f.parent.parent.relative_to(KB))
    if page in (ROOT, ME): continue
    for u in json.loads(f.read_text()):
        lab = u.get('label', ''); target = lab.split(':', 1)[1] if lab.startswith('owned:') else u.get('where') or page
        if target == ROOT and u.get('key') and L.norm(u['key']) not in stay: others.setdefault(page, []).append([u['id'], 'here' if L.norm(u['key']) in me else 'NOT HERE', u['key'][:60]])
own = [{'id': n + 1, 'tab': u['tab'], 'section': u['section'], 'text': u['text'], 'label': u['label'], 'key': u['key'], 'where': '', 'root_id': u['id']} for n, u in enumerate(mine)]
json.dump(own, open(f'{H}/ledger.json', 'w'), indent=1, ensure_ascii=False); json.dump({'rekey to owned:' + ME: [u['id'] for u in mine], 'other pages, units labelled owned by the root': others, 'only in A8 (the cards of the child pages), nowhere else': [[u['id'], u['key'], u['text'][:160]] for u in lost]}, open(f'{H}/review/root_units.json', 'w'), indent=1, ensure_ascii=False)
print({k: (len(v), [x[0] for x in v if x[1] != 'here']) for k, v in others.items()}); print(len(units), 'root units;', len(mine), 'move here;', len(lost), 'stood only in A8:'); [print('  ', u['id'], u['label'], '|', u['key'], '|', u['text'][:130]) for u in lost]
