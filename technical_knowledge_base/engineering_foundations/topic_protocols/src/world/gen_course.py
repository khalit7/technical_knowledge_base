"""Prints NTW's COURSE from ../course.md (titles, questions, slogans); the parts' questions and 'After it you can' lines are written here, the plan has none.
python3 gen_course.py puts it into world_draw.js between the two marks. check_draw.mjs compares it with the plan."""
import json, os, re
HERE = os.path.dirname(os.path.realpath(__file__))
PARTS = [('How does a question reach a computer on the other side of the world, and the whole answer come back?', 'follow a question packet by packet, say why a fast line can be slow, and tell a refused, silent and broken connection apart'),
         ('How can two computers that never met talk so that nobody else can read it?', 'say what a listener sees, and read a certificate error'),
         ('How does one program ask another for something?', 'read and write a request by hand, design an API that others can use, and repeat a request safely'),
         ('What changes when the answer is not finished yet?', 'stream an answer, go on after a cut, and choose who may speak first'),
         ('How does the server know who asks, and what they may do?', 'choose between a key, a cookie and a signed token, and let an app act for you without your password'),
         ('How do models use tools, and agents each other?', 'offer a tool to any model, near or far, and hand a task to another agent'),
         ('How do you reach your own machines, and where do you look when something fails?', 'log in through a jump host, open a tunnel, and find the broken layer from the outside in')]
parts, lessons, part = [], [], -1
for l in open(HERE + '/../course.md'):
    c = [x.strip() for x in l.split('|')][1:-1]
    if len(c) < 6: continue
    if c[0].startswith('Part '): part += 1; parts.append(dict(n=part + 1, name=c[1], question=PARTS[part][0], after=PARTS[part][1], lessons=[]))
    elif c[0].isdigit() and len(c) == 6:
        n = int(c[0]); parts[-1]['lessons'].append(n); d = dict(n=n, title=re.sub(r'\s*\([^()]*\)$', '', c[1]), question=c[2], slogan=c[4])
        if c[5] == 'wider': d['wider'] = True
        lessons.append(d)
assert len(parts) == 7 and [l['n'] for l in lessons] == list(range(23))
J = lambda v: json.dumps(v, ensure_ascii=False)
text = 'const COURSE={parts:[\n' + ',\n'.join(' ' + J(p) for p in parts) + '],\nlessons:[\n' + ',\n'.join(' ' + J(l) for l in lessons) + ']};'
f = HERE + '/world_draw.js'; s = open(f).read(); a, b = s.index('/*COURSE*/') + 10, s.index('/*END*/'); open(f, 'w').write(s[:a] + '\n' + text + '\n' + s[b:])
