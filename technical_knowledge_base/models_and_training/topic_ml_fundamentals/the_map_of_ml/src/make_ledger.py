"""Label the ledger drafted by html_utils/ledger.py init and add the units that came from the root (out/root_units.json).
A new page: a sentence is its own key (its first 90 characters). Rerun after an edit: delete ledger.json, init, this (root_units.py had its last run before the tabs left the root; its result, with each unit's old label, is out/root_units.json)."""
import json, sys
from pathlib import Path
sys.dont_write_bytecode = True
H = Path(__file__).resolve().parent; KB = H.parents[3]; M = 'models_and_training/topic_ml_fundamentals'; ME = M + '/the_map_of_ml'
sys.path.insert(0, str(KB.parent / 'html_utils')); import ledger as G
L = [u for u in json.loads((H / 'ledger.json').read_text()) if 'from the root' not in u.get('note', '')]; vis = G.norm(G.visible(ME)); fat = 0
moved = [o for o in json.loads((H / 'out/root_units.json').read_text()) if o['page'] == ME]
for u in L:
    k = G.norm(u['text'])[:90].strip(); u['where'] = ''
    if u['tab'] == 'page' or k not in vis: u.update(label='fat', key='', note='header, or a sentence cut by a figure or a formula'); fat += 1
    else: u.update(label='depth' if u['tab'] in ('t-adv', 't-defaults', 't-more') else 'core', key=k)
old = {u['id']: u for u in json.loads((KB / M / 'src/ledger.json').read_text())}; n = max(u['id'] for u in L)
for o in moved:
    n += 1; u = old[o['id']]; L.append(dict(id=n, tab=o['tab'], section=u['section'], text=u['text'], label=o['label'], key=o['key'], where='', note=f"from the root, its unit {o['id']}"))
(H / 'ledger.json').write_text(json.dumps(L, indent=1, ensure_ascii=False) + '\n'); print(len(L), 'units,', len(moved), 'from the root,', fat, 'fat')
