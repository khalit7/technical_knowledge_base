"""Is the table that is asked about on the page? Share of its rows whose numbers stand in the page's text layer, and whether each value asked for was written by any reader or stands in the layer. Usage: python check_onpage.py <folder of common.py>"""
import sys; sys.path.insert(0,sys.argv[1])
from common import *
P=load('pages.json'); d=lambda s: re.sub(r'\D','',norm(s))
RD=[load(f'read/{r}_digital.json') for r in ('docling','lighton','qwen')]
bad=[]
for p in P:
    L=d(p['layer']); numsL=__import__('collections').Counter(numbers(p['layer']))
    cells=[c for r in p['grid']['body'] for c in r if len(d(c))>=3]
    # rows whose numbers stand on the page in the row's order
    rows=[r for r in p['grid']['body'] if sum(len(d(c)) for c in r)>=4]
    def near(r):
        ns=[n for c in r for n in numbers(c)]; return sum(n.replace('.','').lstrip('-') in L for n in ns)/len(ns)
    share=sum(near(r)>=.9 for r in rows)/max(1,len(rows))
    q=[any(numbers(q_['value'])==numbers(c) for x in RD for g in tables(x[p['id']]['text']) for row in g for c in row) or d(q_['value']) in L or all(n in numsL for n in numbers(q_['value'])) for q_ in p['questions']]
    if share<.9 or not all(q): bad.append((round(share,2),p['id'],p['set'],len(p['grid']['body']),q,[x['value'] for x in p['questions']]))
for b in sorted(bad): print(b)
