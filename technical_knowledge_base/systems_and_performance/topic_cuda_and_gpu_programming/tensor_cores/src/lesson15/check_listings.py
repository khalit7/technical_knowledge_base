"""Cuts the listings out of the built page, builds and runs them as printed, and the variants that the text tells in words. Prints one line for each; run.sh listings keeps them in out/listings.txt.
usage: python3 check_listings.py <build folder> <wrapper of the card's lock>"""
import html, os, re, subprocess as sp, sys
H = os.path.dirname(os.path.realpath(__file__)); B, card = sys.argv[1:]; page = open(H + '/../../index.html').read(); bad = 0
pre = [html.unescape(x) for x in re.findall(r'<pre class="tc-code[^"]*">([\s\S]*?)</pre>', page)]; one = next(p for p in pre if 'int main()' in p and 'one_product' in p); mat = next(p for p in pre if 'int main()' in p and 'matmul_early' in p)
def rep(s, a, b, n=1): assert s.count(a) == n, (a, s.count(a)); return s.replace(a, b)
def say(ok, *t):
    global bad; bad += not ok; print('ok   ' if ok else 'WRONG', *t, flush=True)
card1 = card   # all on card 0; these runs are short
def go(name, src, want, card=card1, more=()):
    f = f'{B}/listing'; open(f + '.cu', 'w').write(src); c = sp.run(['nvcc', '-arch=sm_120', f + '.cu', *more, '-o', f], capture_output=True, text=True)
    r = None if c.returncode else sp.run([*card.split(), f], capture_output=True, text=True); o = c.stderr if r is None else r.stdout.strip() or f'exit {r.returncode}: {r.stderr.strip()[-150:]}'; say(re.search(want, o), name, '|', o.replace('\n', '; ')[:430])
L = ['-L' + B + '/links', '-lcublas', '-Xlinker', '-rpath=' + os.environ['CUDA_HOME'] + '/lib']; W = r'1000 results checked, 0 wrong[\s\S]*checked, 0 wrong[\s\S]*checked, 0 wrong'
go('one_product.cu', one, r'Wrong: 128 of 128[\s\S]*Wrong: 0 of 128')
ones = re.sub(r'= __float2bfloat16\([^;]*\);', '= __float2bfloat16(1);', one); assert ones.count('bfloat16(1);') == 2; go('Your turn 1: only ones, nothing is found', ones, r'right is +16 [\s\S]*Wrong: 0 of 128[\s\S]*Wrong: 0 of 128')
sw = rep(rep(rep(one, '  a[1] = pair(A[(g', '  a[X] = pair(A[(g'), '  a[2] = pair(', '  a[1] = pair('), 'a[X]', 'a[2]'); go('Your turn 2: a[1] and a[2] exchanged', sw, r'Wrong: 128 of 128[\s\S]*Wrong: [1-9]\d* of 128')
go('matmul_tensor.cu', mat, W, card, L); go('Your turn 3: n = 3968', rep(mat, 'const int n = 4096;', 'const int n = 3968;'), W, card, L)
go('section 5: one patch dealt from the wrong rows is found', rep(mat, '&a[r + m * 16 + lane % 16][lane / 16 * 8]', '&a[r + m * 16 % 48 + lane % 16][lane / 16 * 8]', 2), r'checked, [1-9]\d* wrong', card1, L)
for k, src in (('tensor_core', one), ('one_product', one), ('deal_rows', mat)): q = next((q for q in pre if 'int main()' not in q and re.match(r'__\w+__ \w+ ' + k + r'\(', q)), ''); say(q and q.strip() in src, 'the function shown alone is the one in the program |', k)
q = next(q for q in pre if q.startswith('// WRONG')).split('\n')[1:]; say(len(q) == 3 and all(l in one for l in q), 'the wrong lines are those of as_one_would_guess')
q = [html.unescape(x) for x in re.findall(r'<pre class="tc-code">([\s\S]*?)</pre>', page[page.index('class="tc-five"'):page.index('<h3>The loads, counted')])]; say(len(q) == 5 and '\n'.join(q) in mat, 'the five steps of the loop, put together, are the loop of matmul_tensor')
print('problems', bad); sys.exit(bool(bad))
