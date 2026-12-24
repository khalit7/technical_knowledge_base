"""The workbench's cutters in the browser code against runs/chunks.py: same chunks on both papers, same "whole" and "found". Run: ~/kb_data/rag/venv/bin/python -B check_cutters.py (needs node)"""
import json, os, subprocess, sys
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H + '/runs')
from chunks import *
JS = "const fs=require('fs');globalThis.window=globalThis;globalThis.document={getElementById:()=>null};eval(fs.readFileSync('%s/parts/50_js_ck_data.js','utf8'));eval(fs.readFileSync('%s/parts/52_js_ck_wb.js','utf8'));const o={};for(const p of CKD.papers){const d=CKW.paper(p);for(const m of ['windows','sentences','own'])for(const n of [50,100,200,400]){const C=CKW.CUT[m](d,n,0);o[[p.id,m,n]]=[C,p.questions.map(q=>[CKW.whole(C,q),CKW.found(CKW.read(d,C,1000),q)])]}o[[p.id,'windows-over50',200]]=[CKW.CUT.windows(d,200,50),[]]}console.log(JSON.stringify(o))" % (H, H)
R = json.loads(subprocess.run(['node', '-e', JS], capture_output=True, text=True, check=True).stdout); P, Q, _, _ = load(); bad = 0
for k, (C, S) in R.items():
    i, m, n = k.split(','); p = P[i]; mine = CUTS[f'windows-200-over50' if 'over' in m else f'{m}-{n}'](p); bad += [list(x) for x in mine] != C
    if S:
        qs = {q['question']: q for q in Q if q['paper'] == i}; order = [x['question'] for x in next(y for y in json.load(open(H + '/runs/papers.json')) if y['id'] == i)['questions']]
        bad += [[whole(mine, qs[x]), found(read(p, mine, 1000)[0], qs[x])] for x in order] != S
print(len(R), 'cuts compared,', bad, 'different'); sys.exit(bad > 0)
