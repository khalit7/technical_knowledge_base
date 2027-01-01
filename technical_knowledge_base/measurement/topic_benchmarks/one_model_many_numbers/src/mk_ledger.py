"""The knowledge units this page takes over from the topic's front page (its src/ledger.json, units 53 to 95, 115 to 122 and 304 to 323): writes ledger.json.
Labels: core, depth, fat (words that carried no knowledge), owned (the detail stands on another page), as html_utils/ledger.py reads them."""
import json, os
H = os.path.dirname(os.path.realpath(__file__)); U = json.load(open(f'{H}/../../src/ledger.json')); K = json.load(open(f'{H}/ledger_keys.json')); out = []
for u in U:
    n = int(str(u['id']).lstrip('u'))
    if 53 <= n <= 95 or 115 <= n <= 122 or 304 <= n <= 323:
        u = dict(u); u.pop('where', None); k = K.get(str(n))
        if k: u.update(k)
        out.append(u)
json.dump(out, open(f'{H}/ledger.json', 'w'), ensure_ascii=False, indent=1); print(len(out))
