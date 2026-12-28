"""Cuts the listings out of the built page, runs the four programs as printed, and the variants that the text tells in words. One line for each. usage: python3 check_listings.py <build folder> <wrapper of the card's lock>"""
import html, os, re, subprocess as sp, sys
H = os.path.dirname(os.path.realpath(__file__)); B, card = sys.argv[1:]; page = open(H + '/../../index.html').read(); bad = 0
pre = [html.unescape(x) for x in re.findall(r'<pre class="tt-code[^"]*">([\s\S]*?)</pre>', page)]
def say(ok, *t):
    global bad; bad += not ok; print('ok   ' if ok else 'WRONG', *t, flush=True)
def rep(s, a, b): assert s.count(a) == 1, a; return s.replace(a, b)
prog = {k: next(p for p in pre if p.startswith(s)) for k, s in dict(square='# the square kernel in Triton', ten='# ten numbers in tiles', softmax='# softmax over rows', matmul='# matmul in Triton').items()}
jobs = [('square.py', prog['square'], r'wrong: 0 of 1000'), ('ten_numbers.py', prog['ten'], r'\[7\.0, 7\.0\][\s\S]*behind it: (?!\[7\.0, 7\.0\])'), ('softmax.py', prog['softmax'], r'one row[\s\S]*eight rows[\s\S]*torch\.softmax'), ('matmul.py', prog['matmul'], r'Triton 125\.335')]
one = rep(prog['softmax'], 'softmax[(rows,)](x, y, cols, COLS=64)', 'softmax[(rows,)](x, y, cols, COLS=64, num_warps=1)')
jobs += [('your turn 2 and 3: one warp', one + '\np = one().asm["ptx"]\nprint("bar.sync", p.count("bar.sync"), "shfl", p.count("shfl."))\n', r'bar\.sync 0'),
         ('section 6: what a launch gives back', prog['softmax'].replace('one = lambda', '\nk = softmax[(rows,)](x, y, cols, COLS=64)\nprint(len(k.asm["ptx"]) > 1000, k.metadata.num_warps * 32, k.metadata.shared)\nraise SystemExit\none = lambda'), r'True 128 8'),
         ('section 1: a tile of 5', rep(prog['ten'], 'TILE=4)', 'TILE=5)'), r"arange's range must be a power of 2")]
for i, (n, s, want) in enumerate(jobs):
    f = f'{B}/listing{i}.py'; open(f, 'w').write(s)
    r = sp.run([*card.split(), 'python', '-W', 'ignore', f], capture_output=True, text=True); o = r.stdout.strip() + ('' if r.returncode == 0 else '\n' + '\n'.join(l for l in r.stderr.strip().split('\n') if 'Error' in l)[-300:]); say(re.search(want, o), n, '|', o.replace('\n', '; ')[:420])
for p in pre:
    m = re.match(r'(?:#[^\n]*\n)?@triton\.jit\ndef (\w+)', p)
    if m and 'import torch' not in p and m[1] != 'matmul': k = p.split('\n\n')[0]; say(any(k in q for q in prog.values()), 'the kernel shown alone is the one in its program |', m[1])
three = [p for p in pre if p.startswith('@triton.jit\ndef matmul') or p.startswith('    for start in') or p.startswith('    in_c =')]; say(len(three) == 3 and '\n'.join(three) in prog['matmul'], 'the three parts of the matmul are its kernel')
two = [p for p in pre if 'fast = torch.compile(model)' in p]; say(len(two) == 1 and all(x in open(H + '/wrap.py').read() for x in two[0].split('\n\n')[:2]), 'section 8: the two functions are those of wrap.py, which ran')
print('problems', bad); sys.exit(bool(bad))
