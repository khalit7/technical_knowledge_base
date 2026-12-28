"""Cuts the listings out of the built page, builds and runs them as printed, and the variants that the text tells in words. One line for each; run.sh listings keeps them in out/listings.txt.
usage: python3 check_listings.py <build folder> <wrapper of the card's lock>"""
import html, os, re, subprocess as sp, sys
H = os.path.dirname(os.path.realpath(__file__)); B, card = sys.argv[1:]; page = open(H + '/../../index.html').read(); bad = 0
pre = [html.unescape(x) for x in re.findall(r'<pre class="rb-code[^"]*">([\s\S]*?)</pre>', page)]
full = {k: next(p for p in pre if 'int main()' in p and f'__global__ void {k}(' in p) for k in ('square_all', 'follow', 'matmul_patch', 'square')}
def rep(s, a, b): assert s.count(a) >= 1, a; return s.replace(a, b)
def go(name, src, want, *flags):
    global bad; f = f'{B}/listing'; open(f + '.cu', 'w').write(src); c = sp.run(['nvcc', '-arch=sm_120', *flags, f + '.cu', '-o', f], capture_output=True, text=True)
    o = (c.stdout + c.stderr).strip() + '\n' + ('' if c.returncode else sp.run([*card.split(), f], capture_output=True, text=True).stdout.strip()); ok = bool(re.search(want, o)); bad += not ok; print('ok   ' if ok else 'WRONG', name, '|', o.strip().replace('\n', '; ')[-260:], flush=True)
go('launch_shapes.cu', full['square_all'], r'^\s*(?:.*: +\d+ us, 0 wrong\n?){5}$'); go('wait.cu', full['follow'], 'last place right'); go('matmul_patch.cu', full['matmul_patch'], '1000 results checked, 0 wrong'); go('ask.cu', full['square'], 'at once on an SM: 6')
s = rep(rep(rep(full['square_all'], 'shapes[5]', 'shapes[6]'), '{8388608, 32}', '{8388608, 32}, {524288, 512}'), 's < 5', 's < 6'); go('Try it: a sixth shape', s, r'524288 thread blocks of  512: +\d+ us, 0 wrong')
go('Your turn 3: limit 48', full['matmul_patch'], r'spill stores[\s\S]*Used 48 registers[\s\S]*0 wrong', '-Xptxas', '-v', '-maxrregcount=48')
go('section 3: 4 x 4 results', rep(full['matmul_patch'], 'P = 8;', 'P = 4;'), r'Used 56 registers[\s\S]*16384 bytes smem[\s\S]*0 wrong', '-Xptxas', '-v')
k = next(p for p in pre if p.startswith('__global__ void') is False and '__global__ void square_all' in p and 'int main' not in p); ok = k in full['square_all']; bad += not ok; print('ok   ' if ok else 'WRONG', 'the kernel shown alone is the one in the program')
print('problems', bad); sys.exit(bool(bad))
