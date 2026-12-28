"""Cuts the listings out of the built page, builds and runs them as printed, and the variants that the text tells in words. One line for each; run.sh listings keeps them in out/listings.txt.
usage: python3 check_listings.py <build folder>   (card: the wrapper of the card's lock, from env.sh)"""
import html, os, re, subprocess as sp, sys
H = os.path.dirname(os.path.realpath(__file__)); B = sys.argv[1]; page = open(H + '/../../index.html').read(); bad = 0
pre = [html.unescape(x) for x in re.findall(r'<pre class="fa-code[^"]*">([\s\S]*?)</pre>', page)]; whole = lambda *k: next(p for p in pre if all(x in p for x in k))
flash, plain, online = whole('int main()', 'void flash('), whole('int main()', 'make_scores'), whole('import torch', 'randn(3, places')
def rep(s, a, b, n=1): assert s.count(a) == n, (a, s.count(a)); return s.replace(a, b)
def say(ok, *t):
    global bad; bad += not ok; print('ok   ' if ok else 'WRONG', *t, flush=True)
def go(name, src, want, more=''):
    f = f'{B}/listing'; open(f + '.cu', 'w').write(src); r = sp.run(['bash', '-c', f'. ~/kb_data/cuda/env.sh; nv {f}.cu -o {f} {more} && card {f}'], capture_output=True, text=True); o = r.stdout.strip() or r.stderr[-300:]; say(re.search(want, o), name, '|', re.sub(r'\s*\n\s*', '; ', o)[:400])
def py(name, src, want):
    f = f'{B}/listing.py'; open(f, 'w').write(src); r = sp.run(['nice', '-n', '15', 'python', f], capture_output=True, text=True, env=dict(os.environ, CUDA_VISIBLE_DEVICES='', OMP_NUM_THREADS='4')); o = r.stdout.strip() or r.stderr[-300:]; say(re.search(want, o), name, '|', o.replace('\n', '; '))
py('online.py', online, r'difference 2\.98\S*e-07'); py('Your turn 1a: factor = 1', re.sub(r'factor = torch\.exp\(most - now\)', 'factor = 1', online), r'difference 0\.\d')
s = rep(online, 'range(0, places, 64)', 'range(0, places, 256)'); s = rep(s, 'k[t:t + 64]', 'k[t:t + 256]'); s = rep(s, 'arange(t, t + 64)', 'arange(t, t + 256)'); s = rep(s, 'v[t:t + 64]', 'v[t:t + 256]'); py('Your turn 1b: 256 keys at a time', s, r'difference \d\.\d+e-07')
go('flash.cu', flash, ' 0 wrong'); go('Your turn 2 : no correction', rep(flash, 'expf(most[r] - now[r])', '1.0f'), r'checked, [1-9]\d* wrong'); go('Your turn 3 : all tiles', rep(flash, 'tile <= row', 'tile < places'), ' 0 wrong')
go('plain.cu', plain, ' 0 wrong', '-L$CUDA_HOME/lib -l:libcublas.so.13 -Xlinker -rpath=$CUDA_HOME/lib')
lp = [html.unescape(x) for x in re.findall(r'<pre class="fa-code">([\s\S]*?)</pre>', page[page.index('class="fa-five"'):page.index('writes out all turns of a small loop')])]; flat = lambda s: re.sub(r'\s+', ' ', s); lp = [lp[k] for k in (2, 3, 4, 5, 0, 6, 1, 7)] if len(lp) == 8 else lp; say(len(lp) == 8 and flat(' '.join(lp)) in flat(flash), 'the eight pieces of the loop, put together, are the program\'s')
w = whole('void flash_wide('); W = flash[:flash.index('// Q, K, V, out')] + w[w.index('// 32 queries'):] + '\n' + flash[flash.index('const int heads'):]; W = rep(W, 'flash<<<dim3(places / 64, heads), 128>>>', 'flash_wide<<<dim3(places / 128, heads), 128>>>'); go('A1: flash_wide', W, ' 0 wrong')
new = [re.sub(r' +//.*', '', x).strip() for x in whole('all heads side by side').split('\n')]; W2 = rep(rep(W, 'int row = blockIdx.x * 128;', new[0]), 'int head = blockIdx.y * places * 64;', new[1]); W2 = re.sub(r'flash_wide<<<dim3[^;]*places\);', lambda _: new[2].replace('(Q, K, V, out, places)', '(cards[0], cards[1], cards[2], card_out, places)'), W2, count=1); go('section 8: longest first, with the three lines of the page', W2, ' 0 wrong')
print('problems', bad); sys.exit(bool(bad))
