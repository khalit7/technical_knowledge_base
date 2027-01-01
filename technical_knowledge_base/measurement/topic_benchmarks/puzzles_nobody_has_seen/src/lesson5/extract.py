"""Cuts what the page needs out of ARC Prize's three leaderboard files (arcprize.org/media/data/leaderboard/v1.json, v2.json, v3.json; the copies of 21 December 2026, read on 1 January 2027).
usage: python3 extract.py <folder with the three files>; writes inputs/arcprize_2026-12-21.json"""
import json, os, sys
H = os.path.dirname(os.path.realpath(__file__)); out = {}
for v in ('v1', 'v2', 'v3'):
    d = json.load(open(f'{sys.argv[1]}/{v}.json'))
    out[v] = dict(generated=d['generatedAt'], rows=[[e['modelDisplayName'], e['datasetId'].split('_', 1)[1], round(100 * (e['score'] or 0), 2), round(e.get('costPerTask') or 0, 4), round(e.get('cost') or 0), (e.get('modelReleaseDate') or '')[:10]] for e in d['evaluations']])
open(f'{H}/../inputs/arcprize_2026-12-21.json', 'w').write(json.dumps(out, ensure_ascii=False, separators=(',', ':')).replace('],[', '],\n['))
