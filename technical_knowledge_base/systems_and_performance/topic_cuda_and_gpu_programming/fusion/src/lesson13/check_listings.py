"""Cuts the listings out of the built page, builds and runs them as printed, and the variants that the text tells in words. Prints one line for each; run.sh listings keeps them in out/listings.txt.
usage: python3 check_listings.py <build folder> <wrapper of the card's lock>"""
import html, os, re, subprocess as sp, sys
H = os.path.dirname(os.path.realpath(__file__)); B, card = sys.argv[1:]; page = open(H + '/../../index.html').read(); bad = 0
pre = [html.unescape(x) for x in re.findall(r'<pre class="fu-code[^"]*">([\s\S]*?)</pre>', page)]
main = next(p for p in pre if 'int main()' in p and 'void joined(' in p); total = next(p for p in pre if 'int main()' in p and 'void joined_wrong(' in p)
def rep(s, a, b): assert s.count(a) == 1, a; return s.replace(a, b)
def say(ok, *t):
    global bad; bad += not ok; print('ok   ' if ok else 'WRONG', *t, flush=True)
def go(name, src, want):
    f = f'{B}/listing'; open(f + '.cu', 'w').write(src); c = sp.run(['nvcc', '-arch=sm_120', f + '.cu', '-o', f], capture_output=True, text=True)
    r = None if c.returncode else sp.run([*card.split(), f], capture_output=True, text=True); o = c.stderr if r is None else r.stdout.strip() or f'exit {r.returncode}: {r.stderr.strip()[-150:]}'; say(re.search(want, o), name, '|', o.replace('\n', '; ')[:330])
RIGHT = r'wrong: 0 with three kernels, 0 with one'
go('fusion.cu', main, RIGHT + r'\nnot exactly alike: 0 of 134217728'); go('whole_sum.cu', total, r'^one launch: +1048320 of 1048576 wrong.*\ntwo launches: +0 of 1048576 wrong')
two = '__global__ void scale_mask(const float* x, float* y, int n, float f) {\n  int i = blockIdx.x * blockDim.x + threadIdx.x;\n  if (i < n) y[i] = i % 64 > i / 64 % 64 ? -INFINITY : x[i] * f;\n}\n\n'
s = rep(main, 'const int rows = 2097152', two + 'const int rows = 2097152'); s = rep(s, 'joined<<<(rows + 7) / 8, 256>>>(cx, cy, rows, f);', '{ scale_mask<<<(n + 255) / 256, 256>>>(cx, cb, n, f); softmax<<<(rows + 7) / 8, 256>>>(cb, cy, rows); }'); go('Your turn 2: scale and mask joined, softmax apart (its time is in the line "joined")', s, RIGHT)
s = rep(rep(main, '  float v0 = lane > last ? -INFINITY : x[i] * f;', '  float p = x[i], q = x[i + 32];\n  float v0 = lane > last ? -INFINITY : p * f;'), 'lane + 32 > last ? -INFINITY : x[i + 32] * f', 'lane + 32 > last ? -INFINITY : q * f'); go('Your turn 3: every score is read', s, RIGHT)
go('section 6: one thread block only, the wrong kernel looks right', rep(total, 'const int n = 1048576;', 'const int n = 256;'), r'^one launch: +0 of 256 wrong.*\ntwo launches: +0 of 256 wrong')
say('joined<<<(rows + 7) / 8, 256>>>(cx, cy, rows, f);' in main and any(q.startswith('joined<<<(rows + 7) / 8, 256>>>(cx, cy, rows, f);') for q in pre), 'the launch shown in section 3 is the one in fusion.cu')
for f, k, whole in [('fusion.cu', n, main) for n in ('scale', 'mask', 'softmax', 'joined')] + [('whole_sum.cu', n, total) for n in ('joined_wrong', 'add_all', 'divide')]:
    q = next((q for q in pre if 'int main()' not in q and f'__global__ void {k}(' in q), ''); say(q and all(b.strip() in whole for b in q.split('\n\n')), 'the kernel shown alone is the one in', f, '|', k)
q = next(q for q in pre if 'int main()' not in q and 'warp_sum(float v)' in q); say(all(b in main for b in q.split('\n\n')), 'the helper functions shown alone are the ones in fusion.cu')
a, b = (main[main.index(f'void {k}('):] for k in ('softmax', 'joined')); cut = lambda t: t[t.index('float m = '):t.index('\n}\n')]; say(cut(a) == cut(b), 'from float m on, joined is softmax letter for letter')
print('problems', bad); sys.exit(bool(bad))
