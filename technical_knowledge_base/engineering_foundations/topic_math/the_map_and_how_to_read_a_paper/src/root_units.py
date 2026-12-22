"""Where every core and depth unit of the root's Advanced, Notation and Gradient-lab tabs lives once those tabs leave the root.
Writes out/root_units.json; prints the units with no home. root_keys.json: id -> new key here, or "page|word", or "fat: reason". Run after build.sh."""
import json, sys, collections
from pathlib import Path
sys.dont_write_bytecode = True
H = Path(__file__).resolve().parent; KB = H.parents[3]; M = 'engineering_foundations/topic_math'; ME = M + '/the_map_and_how_to_read_a_paper'
sys.path.insert(0, str(KB.parent / 'html_utils')); import ledger as G
root = G.visible(M); cuts = [root.index(f'id="{t}"') for t in ('t-read', 't-notation', 't-adv', 't-grad', 't-more') if f'id="{t}"' in root]
if 'id="t-notation"' not in root: sys.exit('the tabs are no longer on the root: out/root_units.json is the last result, kept')
def tab(name):
    a = root.index(f'id="{name}"'); return root[a:min([c for c in cuts if c > a] or [len(root)])]
stay = G.norm(root[:root.index('id="t-read"')] + tab('t-read') + tab('t-more')); go = {t: G.norm(tab(t)) for t in ('t-adv', 't-notation', 't-grad')}
cache = {ME: G.norm(G.visible(ME))}
def on(p, k):
    if p not in cache: cache[p] = G.norm(G.visible(p))
    return G.norm(k) in cache[p]
K = json.loads((H / 'root_keys.json').read_text()); out, miss = [], []
units = json.loads((KB / M / 'src/ledger.json').read_text())
for u in units:
    if u['label'] not in ('core', 'depth') or not u['key']: continue
    k = G.norm(u['key'])
    if k in stay: continue
    t = next((t for t in go if k in go[t]), None)
    if not t: continue
    x = K.get(str(u['id'])); p, key, why = ME, u['key'], ''
    if x and x.startswith('fat: '): p, key, why = '', '', x[5:]
    elif x and '|' in x: p, key = x.split('|', 1); p = M + '/' + p
    elif x: key = x
    if p and not on(p, key): miss.append((u['id'], t, u['text'][:170], '#', key[:90]))
    out.append(dict(id=u['id'], tab=t, page=p, key=key, why=why))
(H / 'out/root_units.json').write_text(json.dumps(out, indent=0, ensure_ascii=False) + '\n')
print(collections.Counter((o['tab'], o['page'].split('/')[-1] or 'dropped') for o in out)); print(len(out), 'units,', len(miss), 'misses')
for m in miss: print(*m)
sys.exit(bool(miss))
