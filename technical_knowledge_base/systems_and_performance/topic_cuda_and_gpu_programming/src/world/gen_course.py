"""Prints CUW's COURSE from ../course.md (titles, questions, slogans); the parts' questions and 'After it you can' lines are written here, the plan has none.
python3 gen_course.py puts it into world_draw.js between the two marks. check_draw.mjs compares it with the plan."""
import json, os, re
HERE = os.path.dirname(os.path.realpath(__file__))
PARTS = [('How do you get the right answer out of thousands of threads?', 'write a kernel, launch it, and prove that its answer is right'),
         ('Why is a right kernel slow, and how fast could it be?', 'name the limit of a kernel, find the cause that keeps it away from it, and remove it'),
         ('How do you write the operations that a language model spends its time in?', 'write softmax, matmul and attention yourself, and say how far you are from the library and why'),
         ('How much of this can a compiler do for you, and how does PyTorch use what you wrote?', 'write a kernel in Python, read what torch.compile wrote, and train a model with your own operator'),
         ('What happens between the kernels, and between the cards?', 'let copies and kernels overlap, start many small kernels as one, add slopes across two cards, and find the page for a symptom')]
parts, lessons, part = [], [], -1
for l in open(HERE + '/../course.md'):
    c = [x.strip() for x in l.split('|')][1:-1]
    if len(c) < 6: continue
    if c[0].startswith('Part '): part += 1; parts.append(dict(n=part + 1, name=c[1], question=PARTS[part][0], after=PARTS[part][1], lessons=[]))
    elif c[0].isdigit() and len(c) == 6:
        n = int(c[0]); parts[-1]['lessons'].append(n); d = dict(n=n, title=re.sub(r'\s*\([^()]*\)$', '', c[1]), question=c[2], slogan=c[4])
        if c[5] == 'wider': d['wider'] = True
        lessons.append(d)
assert len(parts) == 5 and [l['n'] for l in lessons] == list(range(25))
J = lambda v: json.dumps(v, ensure_ascii=False)
text = 'const COURSE={parts:[\n' + ',\n'.join(' ' + J(p) for p in parts) + '],\nlessons:[\n' + ',\n'.join(' ' + J(l) for l in lessons) + ']};'
f = HERE + '/world_draw.js'; s = open(f).read(); a, b = s.index('/*COURSE*/') + 10, s.index('/*END*/'); open(f, 'w').write(s[:a] + '\n' + text + '\n' + s[b:])
