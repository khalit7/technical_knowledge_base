"""Step 5: the worked question of section 2: its ten nearest by exact search and the ten of the IVF index (4,096 cells, 8 opened). Writes out/question.json.   usage: python -B question.py <row of the question>"""
import html, json, os, sys, numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); L5 = os.path.expanduser(os.environ.get('L5', '~/kb_data/rag/l5')); i = int(sys.argv[1])
q = json.load(open(f'{L5}/queries.json')); s = pd.read_parquet(f'{L5}/sample.parquet', columns=['_id', 'title']); T = np.load(f'{L5}/truth_1000000.npy')[i, :10]; R = np.load(f'{L5}/ivf4096_np8.npy')[i]; g = set(q['rel'][q['queries'][i]])
row = lambda x, o: dict(title=html.unescape(s['title'][x]), marked=s['_id'][x] in g, **{'in': 'both' if x in o else None})
a = [row(x, R) for x in T]; b = [row(x, T) for x in R]
for r in a: r['in'] = r['in'] or 'exact'
for r in b: r['in'] = r['in'] or 'index'
json.dump(dict(row=i, text=q['text'][i], hit=len(set(T) & set(R)), exact=a, index=b), open(f'{HERE}/out/question.json', 'w'), indent=1, ensure_ascii=False); print(q['text'][i], a, b)
