"""generate.py's lines as {paper: {"start-end": line}}: writes ~/kb_data/rag/l11/lines.json."""
from chunks import *
out = {}
for n in ('lines', 'lines-windows'):
    f = f'{BIG}/{n}.answers.json'
    if os.path.exists(f):
        for k, v in json.load(open(f)).items(): i, c = k.split('|'); out.setdefault(i, {})[c] = ' '.join(v.split())
json.dump(out, open(BIG + '/lines.json', 'w'), ensure_ascii=False); print('lines for', len(out), 'papers,', sum(map(len, out.values())))
