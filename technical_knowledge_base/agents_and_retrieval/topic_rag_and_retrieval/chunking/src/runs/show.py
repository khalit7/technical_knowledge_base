import json,sys
s=json.load(open('out/score.json'));m=sys.argv[1]
for k,v in s['table'].items():
    if k.startswith(m): print(f"{k:42s} choose {v['choose']['at 1000']:4d} | report", {a:b for a,b in v['report'].items()})
for k,v in s['diffs'].items():
    if k.startswith(m): x=v['at 1000']; print(f"{k:60s}",'report',x['report'],x['won']['report'],x['lost']['report'],'| all',x['all'],'| choose',x['choose'])
