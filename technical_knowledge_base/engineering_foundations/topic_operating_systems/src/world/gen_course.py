"""Prints OSW's COURSE from ../course.md (titles, questions, slogans); the parts' questions and 'After it you can' lines are written here, the plan has none.
python3 gen_course.py puts it into world_draw.js between the two marks. check_draw.mjs compares it with the plan."""
import json, os, re
HERE = os.path.dirname(os.path.realpath(__file__))
PARTS = [('What is a running program, and who does it ask for things?', 'say what a program does itself and what it asks the kernel for, start and end processes, connect them, and stop a job without losing its work'),
         ('Who runs next, and for how long?', 'work out a schedule by hand, and say why a job is slow while CPUs look free'),
         ('How can every program have all of it?', 'follow an address to its frame, say when memory is really used, and explain why a job was killed'),
         ('What goes wrong when threads share, and how do you wait well?', 'find a lost addition and a deadlock, and serve thousands of connections with one thread'),
         ('What is a file, and when is it safe?', 'explain why the second epoch is faster, and write a checkpoint that survives a power cut'),
         ('How do you box in a program, or a whole system?', 'build a container by hand, box in code you do not trust, and say what a virtual machine adds')]
def title_of(s): return re.sub(r'\s*\([^()]*\)$', '', s)


parts, lessons, part = [], [], -1
for l in open(HERE + '/../course.md'):
    c = [x.strip().strip('*') for x in l.split('|')][1:-1]
    if len(c) < 6: continue
    if c[0].startswith('Part '): part += 1; parts.append(dict(n=part + 1, name=c[1], question=PARTS[part][0], after=PARTS[part][1], lessons=[]))
    elif c[0].isdigit() and len(c) == 6:
        n = int(c[0]); parts[-1]['lessons'].append(n); d = dict(n=n, title=title_of(c[1]), question=c[2].replace('`', ''), slogan=c[4].strip('"'))
        if c[5] == 'wider': d['wider'] = True
        lessons.append(d)
assert len(parts) == 6 and [l['n'] for l in lessons] == list(range(22))
J = lambda v: json.dumps(v, ensure_ascii=False)
text = 'const COURSE={parts:[\n' + ',\n'.join(' ' + J(p) for p in parts) + '],\nlessons:[\n' + ',\n'.join(' ' + J(l) for l in lessons) + ']};'
f = HERE + '/world_draw.js'; s = open(f).read(); a, b = s.index('/*COURSE*/') + 10, s.index('/*END*/'); open(f, 'w').write(s[:a] + '\n' + text + '\n' + s[b:])
