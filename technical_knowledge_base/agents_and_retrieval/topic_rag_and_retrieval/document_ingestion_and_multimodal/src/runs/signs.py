"""Step 6, after the third review. The check of section 5 for made-up numbers, run on LightOnOCR's text of the 148 clean pages: every number of two or more digits is looked up in the page's text layer, first as it stands,
then with the signs written the way page 5 stores them (± and × as 6, − as 2); what is left is an alarm. A miss: one digit changed at random, and the number still passes. Also: the questions that only LightOnOCR's text got right
and Docling's did not, and how many of them have a sign in the value that the text layer stores as a digit. CPU. Writes signs.json. Usage: python signs.py"""
import collections, random
from common import *
P = {p['id']: p for p in load('pages.json') if p['set'] == 'test'}; T = load('read/lighton_digital.json'); rows = load('rows.json'); O = {}
ungrid = lambda t: re.sub(r'</?[A-Za-z!][^<>]*>', ' ', re.sub(r'<sup>.*?</sup>|\[\d+(?:[-\u2013, ]+\d+)*\]|\$\^\{[^}]*\}\$', ' ', t).replace('|', ' | ')); big = lambda x: len(re.sub(r'\D', '', x)) >= 2   # reference marks out, as in score.py
RUN = re.compile(r'(?:[±×] ?|(?<![\w)%.])- ?)?\d[\d.,]*(?:(?: ?[±×] ?(?:- ?)?|(?<=10)-)\d[\d.,]*)*(?: ?×(?= ?g\b))?'); flat = lambda s: re.sub(r'(?<=\d),(?=\d{3}(?!\d))', '', s)
def stored(run): return re.sub(r' ?- ?', '2', re.sub(r' ?[±×] ?', '6', run)).rstrip('.,')
n = first = 0; alarm = []; passes = collections.Counter(); of = collections.Counter(); by = collections.Counter(); rng = random.Random(0)
for i, p in P.items():
    t, layer = re.sub(r'\^\{?(-?\d+)\}?', r'\1', flat(norm(ungrid(T[i]['text'])))), flat(norm(p['layer'])); there = {x.rstrip('.,') for x in NUM.findall(layer)}; truth = {x.rstrip('.,') for x in NUM.findall(flat(norm(ungrid(p['truth']))))}
    for r in RUN.finditer(t):
        run = r.group()
        for m in NUM.finditer(run):
            x = m.group().rstrip('.,')
            if not big(x): continue
            n += 1; step2 = lambda y: any(c in run for c in '±×-') and stored(run[:m.start()] + y + run[m.start() + len(x):]) in there
            if x not in there: first += 1
            if x not in there and not step2(x): alarm.append((i, x, x in truth))
            k = rng.choice([j for j, c in enumerate(x) if c.isdigit()]); y = x[:k] + rng.choice([d for d in '0123456789' if d != x[k]]) + x[k + 1:]; d = min(len(re.sub(r'\D', '', x)), 3); of[d] += 1; a, b = y in there, step2(y); passes[d] += a or b; by['second step only'] += b and not a
O['check'] = {'numbers': n, 'missing as they stand': first, 'alarms': len(alarm), 'pages with an alarm': len({i for i, _, _ in alarm}), 'alarms that stand in the perfect text': sum(b for *_, b in alarm), 'one digit changed, still passes': round(sum(passes.values()) / n, 3), 'two digits': round(passes[2] / of[2], 3), 'more digits': round(passes[3] / of[3], 3), 'passes by the second step only': by['second step only']}
q = {x['id']: x for p in P.values() for x in p['questions']}; only = [i for i, r in rows.items() if r['lighton digital']['kind'] == 'right' and r['docling digital']['kind'] != 'right']
sign = [i for i in only if re.search('[±×-]', norm(q[i]['value'])) and len(re.sub(r'\D', '', rows[i]['docling digital']['answer'])) > len(re.sub(r'\D', '', q[i]['value']))]
O['only LightOnOCR right, not Docling, clean'] = {'questions': len(only), 'a sign of the value copied as a digit': len(sign), 'values': {i: [q[i]['value'], rows[i]['docling digital']['answer']] for i in sign}}
json.dump(O, open(f'{HERE}/signs.json', 'w'), indent=1, ensure_ascii=False); print(json.dumps(O, indent=1, ensure_ascii=False)); print(collections.Counter(i for i, *_ in alarm))
save('signs_alarms.json', alarm)
