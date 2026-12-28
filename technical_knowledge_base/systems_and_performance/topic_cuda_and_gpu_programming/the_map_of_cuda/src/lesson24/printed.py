"""Every whole program of the lesson, cut out of the built page, built and run as printed, with the commands of the five cases; and every piece in the main line, that its lines stand in one of these programs in the same order.
usage: CARD_NAME=<name> python3 lesson24/printed.py; output in out/printed.txt. Programs are built outside the repository."""
import html, os, re, subprocess
H = os.path.dirname(os.path.realpath(__file__)); D = os.path.expanduser('~/kb_data/cuda/review_work/l24/build/page'); os.makedirs(D, exist_ok=True); t = open(H + '/../../index.html').read(); t = t[t.index('id="t-read"'):t.index('id="t-look"')]
un = lambda p: html.unescape(re.sub(r'<[^>]+>', '', p)); W = {n: un(p) for n, p in re.findall(r'<p><b>(\w+\.(?:cu|py))</b>[^<]*(?:<code>[^<]*</code>)?</p><pre class="mp-code">(.*?)</pre>', t, re.S)}; assert len(W) == 11, list(W)
for n, s in W.items(): assert s.strip() == open(f'{H}/{n}').read().strip(), n; open(f'{D}/{n}', 'w').write(s + '\n')
whole = {s.strip() for s in W.values()}; P = [un(p) for p in re.findall(r'<pre class="mp-code">(.*?)</pre>', t, re.S)]; k = 0
for p in P:
    if p.strip() in whole or p.startswith('nsys'): continue
    def inside(s):
        i = 0
        for l in p.split('\n'):
            if l.strip() in ('', '...'): continue
            j = s.find(l.strip(), i)
            if j < 0: return False
            i = j + 1
        return True
    assert any(inside(s) for s in W.values()), p; k += 1
def sh(c, want, code=0):
    r = subprocess.run('. ~/kb_data/cuda/env.sh; ' + c, shell=True, executable='/bin/bash', capture_output=True, text=True, cwd=D); o = r.stdout + r.stderr; assert r.returncode == code and re.search(want, o, re.S), (c, r.returncode, o[-900:]); log.append(f'== {c}\n' + '\n'.join(l[:200] for l in r.stdout.strip().split('\n')))
log = []
for n in W:
    if n.endswith('.cu'): sh(f'nvcc -arch=sm_120 {n} -o {n[:-3]}', '')
sh('card ./batches', r'20 21 22   halves 5 5.5 6'); sh('CUDA_LOG_FILE=stdout card ./batches', r'exceeds correspsonding'); sh('card ./batches_right', 'halves 10 10.5 11'); sh('card ./largest', '9.99999'); sh('card ./largest 1', '9.99932'); sh('card ./largest_right', r'(9\.99999  ){4}9\.99999')
sh('card ./halvings 5', '8 times'); sh('card ./halvings 88', '127 times'); sh('card timeout 6 ./halvings 100', 'launch', 124); sh('card ./halvings_right 100', 'the first at place 700001'); sh('card ./room', 'center_slow: 2.*wrong: 0.*wrong: 0')
sh('card python tiny.py', 'compiled: 4[89]'); sh('card python guard.py', 'as_written'); sh('card python long_text.py', 'Tried to allocate 64.00 GiB', 1); sh('card python long_text_right.py', '134 MB')
s = '\n'.join(log); s = re.sub(r'(acquired|released) .*\n?', '', s); open(H + '/out/printed.txt', 'w').write(re.sub(r'\[[\d:.]+\]\[\d+\]', '', s) + '\n'); print('whole programs', len(W), 'pieces', k, 'ok')
