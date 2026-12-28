"""Cuts the listings out of the built page, builds and runs them as printed, and the variants that the text tells in words. Prints one line for each; run.sh listings keeps them in out/listings.txt.
usage: python3 check_listings.py <build folder> <wrapper of the card's lock>"""
import html, os, re, subprocess as sp, sys
H = os.path.dirname(os.path.realpath(__file__)); B, card = sys.argv[1:]; page = open(H + '/../../index.html').read(); bad = 0
pre = [html.unescape(x) for x in re.findall(r'<pre class="fb-code[^"]*">([\s\S]*?)</pre>', page)]; main = next(p for p in pre if 'int main()' in p and 'times32' in p); many = next(p for p in pre if 'int main()' in p and 'void several(' in p)
def rep(s, a, b, n=1): assert s.count(a) == n, (a, s.count(a)); return s.replace(a, b)
def say(ok, *t):
    global bad; bad += not ok; print('ok   ' if ok else 'WRONG', *t, flush=True)
def go(name, src, want):
    f = f'{B}/listing'; open(f + '.cu', 'w').write(src); c = sp.run(['nvcc', '-O3', '-arch=sm_120', f + '.cu', '-o', f], capture_output=True, text=True)
    r = None if c.returncode else sp.run([*card.split(), f], capture_output=True, text=True); o = c.stderr if r is None else r.stdout.strip() or f'exit {r.returncode}: {r.stderr.strip()[-150:]}'; say(re.search(want, o), name, '|', o.replace('\n', '; ')[:430])
W = r'wrong: 0 [\s\S]*wrong: 0 [\s\S]*wrong: 0 '; go('four_bits.cu', main, W)
no8 = rep(rep(main, '(code - 8) * x[i * 8 + k]', 'code * x[i * 8 + k]'), 'return code - 8;', 'return code;'); go('Your turn 2: without the - 8', no8, r'wrong: 0 [\s\S]*wrong: 2[56]\d{4} [\s\S]*wrong: 2[56]\d{4} ')
pos = rep(no8, 'x[c] = (c * 1365 % 4096 - 2048) / 256.0f;', 'x[c] = c * 1365 % 4096 / 256.0f;'); go('Your turn 2, with positive x only', pos, r'wrong: 0 [\s\S]*wrong: 262144 [\s\S]*wrong: 262144 ')
sc = rep(rep(main, 'part += (code - 8) * x[i * 8 + k];', 'part += (code - 8) * x[i * 8 + k] * scale[(row * words + i) / 4];'), '    sum += part * scale[(row * words + i) / 4];   // 4 words share a scale', '    sum += part;'); go('Your turn 3: the scale inside the loop', sc, W)
one = rep(main, '(code - 8) * (double)scale[i / 32];', '(code - 8 + (i % 4096 == 77)) * (double)scale[i / 32];'); go('section 5: one code of a row wrong by 1 is found', one, r'wrong: 0 [\s\S]*wrong: 2[456]\d+ ')
go('several.cu', many, r'^16 vectors, 8 rows for each warp: \d+ us, wrong: 0 of 66592$')
go('several.cu with 32 vectors and 4 rows', rep(many, 'V = 16, R = 8', 'V = 32, R = 4'), r'wrong: 0 of')
go('several.cu, one row forgotten: found', rep(many, 'w[r][7] * b.w', 'w[0][7] * b.w'), r'wrong: 5\d+ of')
for k in ('times32', 'times4'):
    q = next((q for q in pre if 'int main()' not in q and f'__global__ void {k}(' in q), ''); say(q and q.strip() in main, 'the kernel shown alone is the one in four_bits.cu |', k)
q = next(q for q in pre if 'int main()' not in q and 'float4 a = x[v' in q); flat = lambda s: [l.strip() for l in s.split('\n') if '#pragma' not in l]; say('\n'.join(flat(q)).strip() in '\n'.join(flat(many)), 'the lines shown alone are those of several.cu')
q = next(q for q in pre if 'int main()' not in q and 'float4 a = x[i' in q); say(q.strip() in main, 'the loop shown alone is the one of times4_wide'); say('(float4*)cx' in main, 'the launch hands over (float4*)cx')
print('problems', bad); sys.exit(bool(bad))
