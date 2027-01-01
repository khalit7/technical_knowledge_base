#!/usr/bin/env python3
"""Section 3 of lesson 0: the same 300 MMLU questions, asked in two ways, graded with one key. Section 1: ten of them by hand.
usage: BENCH_MODEL=<folder with tasks/l0.jsonl and answers/l0.jsonl> python3 lesson0/grade.py   (tasks: mk_tasks.py; run: world/runs/card.sh with l0:letter l0:steps)
Writes out/ten.json, out/grades.json (ids and verdicts, no texts) and out/two_ways.txt."""
import json, re, sys
from collections import defaultdict
from pathlib import Path
here = Path(__file__).resolve().parent; sys.path.insert(0, str(here.parent / 'world/runs'))
from common import load, share

TEN = [2399, 7421, 7737, 3274, 4471, 2682, 1793, 4152, 7689, 4411]   # chosen because they are short: their score says nothing about the 300

def first(t):
    """letter way: the letter with which the reply begins"""
    m = re.match(r'\s*\**\(?([A-D])(?![A-Za-z])', t); return m and m[1]

def last(t):
    """steps way: the letter of the last 'Answer: X', bold marks allowed"""
    m = re.findall(r'(?i:answer)\W{0,6}([A-D])(?![A-Za-z])', re.sub(r'\\text|\\boxed', '', t)); return m[-1] if m else None

by = defaultdict(dict)
for t, a in load('l0'): by[t['item']][t['cond']] = (t, a)
by = {k: v for k, v in by.items() if len(v) == 2}; n = len(by); rows = []; second = 0
# way A is the course's one run of this prompt (world/runs, letter0), so that every lesson quotes the same number; our second run of the same prompt, l0:letter, is only counted
WORLD = {x[0]: x[1]['letter0'] for x in json.load(open(here.parent / 'world/runs/grades/mc.json'))['mmlu']}
for i, v in sorted(by.items()):
    (t, a), (_, b) = v['letter'], v['steps']; second += first(a['text']) != WORLD[i]
    rows.append([i, t['subject'], t['gold'], WORLD[i], last(b['text']), a['tokens'], b['tokens'], b['finish']])
L = [r[3] == r[2] for r in rows]; S = [r[4] == r[2] for r in rows]; med = lambda x: sorted(x)[len(x) // 2]
MATH = ('math', 'algebra', 'statistics'); M = [any(w in r[1] for w in MATH) for r in rows]; out = []
say = lambda *x: out.append(' '.join(map(str, x)))
f = lambda d: f"{d['k']} of {d['n']} right = {d['pct']}%, error bar +- {d['pm']} points"
say('questions', n); say('letter only:', f(share(L)), '; median tokens', med([r[5] for r in rows])); say('step by step:', f(share(S)), '; median tokens', med([r[6] for r in rows]))
say('wrong by letter, right by steps', sum(s and not l for l, s in zip(L, S))); say('right by letter, wrong by steps', sum(l and not s for l, s in zip(L, S)))
say('steps: cut at 2,048 tokens', sum(r[7] == 'length' for r in rows), '; no answer line found', sum(r[4] is None for r in rows))
for name, want in (('mathematics', True), ('all other subjects', False)):
    k = [j for j in range(n) if M[j] == want]; say(name + ':', 'letter', f(share(L[j] for j in k)), '| steps', f(share(S[j] for j in k)))
say('the letter prompt asked a second time: another letter on', second, 'questions,', sum(first(v['letter'][1]['text']) == v['letter'][0]['gold'] for v in by.values()), 'right')
say('mathematics subjects:', sorted({r[1] for r, m in zip(rows, M) if m}))
(here / 'out/two_ways.txt').write_text('\n'.join(out) + '\n'); print('\n'.join(out))
(here / 'out/grades.json').write_text('[\n' + ',\n'.join(json.dumps(r) for r in rows) + '\n]\n')
ten = [dict(item=i, subject=by[i]['letter'][0]['subject'], prompt=by[i]['letter'][0]['messages'][0]['content'], key=by[i]['letter'][0]['gold'], letter=WORLD[i], steps=by[i]['steps'][1]['text'], steps_letter=last(by[i]['steps'][1]['text'])) for i in TEN if i in by]
(here / 'out/ten.json').write_text(json.dumps(ten, indent=1, ensure_ascii=False) + '\n')
for t in ten: print(t['item'], t['key'], t['letter'], t['steps_letter'])
