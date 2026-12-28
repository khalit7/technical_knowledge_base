"""Labels src/ledger.json (drafted by html_utils/ledger.py init on 28 December 2026 from the finished page; adapted from the
Fair Cast page's labeller). Units inside the "Since the paper" block are labelled volatile. For every unit not overridden below, the key is
the first run of 8 (then 6, then 4) consecutive words of its text that appears verbatim in the built page, and the label is depth when that
key sits inside a closed <details> block, core otherwise. Units added by hand (NEW) cover the owner links.
Rerun after a rebuild; it prints any unit it cannot place."""
import json, re, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[4] / 'html_utils'))
import ledger  # visible() and norm(), so keys match what ledger.py check reads
PAGE = 'whats_new/papers/looped_weight_space_programming'
ND = 'models_and_training/topic_llm_architecture/the_newest_designs'
OP = 'models_and_training/topic_llm_architecture/opening_up_a_trained_model'
WS = 'whats_new/articles/weight_space_programming'
FAT = {26: 'step heading; its sentences follow as their own units', 31: 'step heading; its sentences follow as their own units', 86: 'sentence fragment: link label (Eq. 7 and 8)', 168: 'sentence fragment: data link label', 197: 'sentence fragment: data link label', 214: 'sentence fragment: data link label', 230: 'sentence fragment: data link label', 289: 'paragraph heading; its sentences follow as their own units'}
KEYS = {}
NEW = [
 ('owned:' + ND, 'Looped transformers in general: the same blocks run several times on each token, what a trained loop buys and costs, and why a trained loop cannot simply be run longer.', 'looped transformer'),
 ('owned:' + OP, 'Probes, activation patching and sparse autoencoders on a trained model, in general.', 'sparse autoencoder'),
 ('owned:' + WS, 'The earlier weight-space programming post: an LLM reading small networks and writing MinAtar and Go policies from zero weights.', 'minatar'),
]
F = HERE / 'ledger.json'
u = json.loads(F.read_text())
raw = (HERE.parent / 'index.html').read_text()
vis = ledger.norm(ledger.visible(PAGE))
body = re.sub(r'<script.*?</script>|<style.*?</style>', ' ', raw, flags=re.S)
det = ' '.join(ledger.norm(d) for d in re.findall(r'<details.*?</details>', body, flags=re.S))
vol = ' '.join(ledger.norm(d) for d in re.findall(r'<details class="mist"[^>]*><summary>Since the paper.*?</details>', body, flags=re.S))
def find_key(text):
    w = ledger.norm(text).split(' ')
    for n in (8, 6, 4):
        for i in range(0, max(1, len(w) - n + 1)):
            k = ' '.join(w[i:i + n])
            if len(k) >= 18 and k in vis and not re.fullmatch(r'[\W\d ]+', k):
                return k
    return ''
bad = 0
for x in u:
    if x.get('added'):
        continue
    if x['id'] in FAT:
        x['label'], x['key'], x['note'] = 'fat', '', FAT[x['id']]; continue
    k = KEYS.get(x['id']) or find_key(x['text'])
    if not k:
        print('UNPLACED', x['id'], x['tab'], x['text'][:200]); bad += 1; x['label'], x['key'] = '', ''; continue
    x['key'] = k
    x['label'] = 'volatile' if k in vol else 'depth' if k in det else 'core'
    if x['label'] == 'volatile': x['where'] = PAGE
have = {x['text'] for x in u if x.get('added')}
n = max(x['id'] for x in u)
for lab, text, key in NEW:
    if text in have:
        continue
    n += 1; u.append({'id': n, 'tab': 't-read', 'section': 'owner links 2026-12-28', 'text': text, 'label': lab, 'key': key, 'where': '', 'added': True})
F.write_text(json.dumps(u, indent=1, ensure_ascii=False) + '\n')
c = {}
for x in u: c[x['label'].split(':')[0]] = c.get(x['label'].split(':')[0], 0) + 1
print('units', len(u), c, 'unplaced', bad)
