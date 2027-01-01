"""Prints BMW's COURSE from ../course.md (titles, questions, slogans); the parts' questions and 'After it you can' lines are written here, the plan has none.
python3 gen_course.py puts it into world_draw.js between the two marks. check_draw.mjs compares it with the plan."""
import json, os, re
HERE = os.path.dirname(os.path.realpath(__file__))
PARTS = [('What is behind one number on a release card?', 'take a score apart, say how old its test is, and ask what ran the model'),
         ('What does an exam measure when every question has a key?', 'correct a score for guessing and for errors in the key, and say what thirty problems can tell'),
         ('How do you grade work instead of answers?', 'say how a test checks code, a repair or a job with many steps, and how each can be fooled'),
         ('Did the model use what it was given?', 'tell finding from reading, and seeing from guessing'),
         ('Is the model pleasant, safe and honest, and who says so?', 'read votes, refusals and "I don\'t know" as pairs of numbers, and say what a low score on a dangerous test proves'),
         ('Which scores matter for what you need?', 'read a whole release, choose the three rows that count for you, and plan the test you run yourself')]
def title_of(s): return re.sub(r'\s*\([^()]*\)$', '', s)


parts, lessons, part = [], [], -1
for l in open(HERE + '/../course.md'):
    c = [x.strip().strip('*') for x in l.split('|')][1:-1]
    if len(c) < 5: continue
    if c[0].startswith('Part '): part += 1; parts.append(dict(n=part + 1, name=c[1], question=PARTS[part][0], after=PARTS[part][1], lessons=[]))
    elif c[0].isdigit() and len(c) >= 5:
        n = int(c[0]); parts[-1]['lessons'].append(n); d = dict(n=n, title=title_of(c[1]), question=c[2].replace('`', ''), slogan=c[3].strip('"'))
        if c[4] == 'wider': d['wider'] = True
        lessons.append(d)
assert len(parts) == 6 and [l['n'] for l in lessons] == list(range(20))
J = lambda v: json.dumps(v, ensure_ascii=False)
text = 'const COURSE={parts:[\n' + ',\n'.join(' ' + J(p) for p in parts) + '],\nlessons:[\n' + ',\n'.join(' ' + J(l) for l in lessons) + ']};'
f = HERE + '/world_draw.js'; s = open(f).read(); a, b = s.index('/*COURSE*/') + 10, s.index('/*END*/'); open(f, 'w').write(s[:a] + '\n' + text + '\n' + s[b:])
