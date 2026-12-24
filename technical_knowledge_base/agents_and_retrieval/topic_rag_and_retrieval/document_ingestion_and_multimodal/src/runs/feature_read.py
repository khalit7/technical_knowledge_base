"""What the readers wrote for the page that the lesson follows (PMC4059661) and for the two pages with fluent mistakes (PMC4650547: 32 DNA sequences; PMC5802453: "insurants"). CPU. Writes feature_read.json."""
from common import *
P = {p['id']: p for p in load('pages.json')}; ID = 'PMC4059661'; R = {f'{r} {v}': load(f'read/{r}_{v}.json') for r in READERS for v in VERSIONS if os.path.exists(path(f'read/{r}_{v}.json'))}
def last_row(t):
    """The row of stage IV as written: the first cells of the last table row that holds 0.77 (0.53."""
    for g in tables(t)[::-1]:
        for row in g:
            if '0.77' in ' '.join(row): return row
    for l in t.split('\n'):
        if '0.77' in l: return [l]
out = {'boxes': R['docling digital'][ID]['items'], 'size': R['docling digital'][ID]['size'], 'row IV': {k: last_row(x[ID]['text']) for k, x in R.items()}}
D = P['PMC4650547']; true = sorted(set(re.findall(r'\b[ACGT]{15,}\b', D['truth']))); out['sequences'] = {'of': len(true), 'in the text layer': sum(t in re.sub(r'\s', '', D['layer']) for t in true)} | {k: sum(t in re.sub(r'\s', '', x['PMC4650547']['text'].upper()) for t in true) for k, x in R.items()}
out['insurants'] = {k: [len(re.findall('insurant', x['PMC5802453']['text'])), len(re.findall('insurer', x['PMC5802453']['text']))] for k, x in R.items()}
json.dump(out, open(f'{HERE}/feature_read.json', 'w'), ensure_ascii=False, indent=0)
for k in ('row IV', 'sequences', 'insurants'): print(k, out[k])
for b in out['boxes']: print(b)
