"""Labels src/ledger.json (drafted by html_utils/ledger.py init on 7 December 2026 from the finished page; adapted from the
Mixture-of-Loops Transformer page's labeller). For every unit not overridden below, the key is the first run of 8 (then 6,
then 4) consecutive words of its text that appears verbatim in the built page, and the label is depth when that key sits
inside a closed <details> block, core otherwise; units inside "Since the paper" are volatile. FAT names the units that are
page furniture (the header line, figure control labels, the tab names). NEW adds the owner links, which live on other pages.
Rerun after a rebuild; it prints any unit it cannot place."""
import json, re, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[4] / 'html_utils'))
import ledger  # visible() and norm(), so keys match what ledger.py check reads
PAGE = 'whats_new/papers/minimax_sparse_attention_2'
AV = 'models_and_training/topic_llm_architecture/attention_variants'
LC = 'models_and_training/topic_llm_architecture/long_context'
MM = 'models_and_training/topic_llm_landscape/minimax'
FAT = {1: 'the header line (title, reading time, date)', 2: 'the data-as-of line'}
KEYS = {}
NEW = [
 ('owned:' + AV, 'Trained sparse attention in general: an indexer that scores, a main branch that attends to the selected tokens, and the NSA, DSA, MoBA, QSA and CSA designs beside this one.', 'sparse attention: keep everything, read a few'),
 ('owned:' + LC, 'KV-cache sizing per token, per layer and per sequence, and the calculator with the MiniMax presets.', 'kv cache growth and compression'),
 ('owned:' + MM, 'MSA itself: the two-branch design with 128-token blocks, a top-k per GQA group and the KV-outer kernel, and the three MiniMax architecture generations around it.', 'msa (minimax sparse attention, m3)'),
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
        x['label'], x['key'], x['note'] = 'fat', '', FAT[x['id']]
        continue
    k = KEYS.get(x['id']) or find_key(x['text'])
    if not k:
        print('UNPLACED', x['id'], x['tab'], x['text'][:160]); bad += 1; x['label'], x['key'] = '', ''; continue
    x['key'] = k
    x['label'] = 'volatile' if k in vol else 'depth' if k in det else 'core'
    if x['label'] == 'volatile':
        x['where'] = PAGE
have = {x['text'] for x in u if x.get('added')}
n = max(x['id'] for x in u)
for lab, text, key in NEW:
    if text in have:
        continue
    n += 1
    u.append({'id': n, 'tab': 't-read', 'section': 'owner links', 'text': text, 'label': lab, 'key': key, 'where': '', 'added': True})
F.write_text(json.dumps(u, indent=1, ensure_ascii=False) + '\n')
c = {}
for x in u:
    c[x['label'].split(':')[0]] = c.get(x['label'].split(':')[0], 0) + 1
print('units', len(u), c, 'unplaced', bad)
