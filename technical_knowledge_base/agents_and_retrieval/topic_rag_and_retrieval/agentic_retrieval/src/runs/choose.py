"""Picks the wording for each side on the 80 practice questions (most right; a tie goes to the shorter) and prints answers that the rule calls right or wrong without an exact match, for reading. Usage: choose.py <reader> [show]"""
import json, sys, os; B = os.path.expanduser('~/kb_data/rag/l14'); H = os.path.dirname(os.path.abspath(__file__)); r = sys.argv[1]
L = lambda a: json.load(open(f'{B}/gen/{r}.practice.{a}.json')); n = {a: sum(x['right'] for x in L(a)) for a in ('loop-A', 'loop-B', 'loop-C', 'one3-P', 'one3-Q')}; f = H + '/out/chosen.json'; o = json.load(open(f)) if os.path.exists(f) else {}
o[r] = {'loop': max('ABC', key=lambda k: n['loop-' + k]), 'one': max('PQ', key=lambda k: n['one3-' + k]), 'right of 80': n}; json.dump(o, open(f, 'w'), indent=1); print(o[r])
if len(sys.argv) > 2:
    Q = {q['id']: q for q in json.load(open(B + '/hotpot_questions.json'))['practice']}; seen = set()
    for a in n:
        for x in L(a):
            k = (x['id'], x['answer'])
            if not x['em'] and x['answer'] and k not in seen: seen.add(k); print('RIGHT' if x['right'] else 'wrong', '|', Q[x['id']]['answer'], '|', x['answer'])
