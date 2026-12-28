"""Cuts the listings out of the built page and runs them as printed, in a fresh folder. usage: run.sh listings (python3 check_listings.py <empty folder>)"""
import html, os, re, subprocess as sp, sys, tempfile, time
H = os.path.dirname(os.path.realpath(__file__)); B = sys.argv[1]; page = open(H + '/../../index.html').read(); bad = 0; own = lambda n: open(f'{H}/{n}').read().rstrip()
pre = [html.unescape(x) for x in re.findall(r'<pre class="wt-code[^>]*>([\s\S]*?)</pre>', page)]
def say(ok, *t):
    global bad; bad += not ok; print('ok   ' if ok else 'WRONG', *t, flush=True)
say(all(l.split('#')[0].strip().split(' = ')[0].rstrip('.) ') in own('search.py') for p in pre if p.startswith('for start in range') for l in p.split('\n')), 'the loop as in search.py')
for n in ('shares.py', 'search.py', 'queue_time.py', 'auto.py', 'layer.py', 'digits.py', 'small_first.py'):
    c = own(n) in pre; say(c, 'printed whole:', n)
    if c: open(f'{B}/{n}', 'w').write(own(n) + '\n')
def go(args, want, env={}):
    for _ in range(30):
        r = sp.run(['bash', os.path.expanduser('~/kb_data/cuda/card_run.sh'), '0', 'python', *args], cwd=B, capture_output=True, text=True, env=os.environ | env)
        if r.returncode not in (3, 4): break
        time.sleep(15)
    o = r.stdout + r.stderr; say(r.returncode == 0 and re.search(want, o), env.get('TORCH_LOGS', ''), *args, r.returncode, '|', '; '.join(l for l in (o if r.returncode else r.stdout).strip().split('\n') if not re.search('^acquired|^released|^USDT|Warning|warn_once', l))[-200:])
go(['shares.py'], r'call 3: +0\.\d ms'); go(['shares.py'], r'def triton_per_fused__softmax', {'TORCH_LOGS': 'kernel_code'}); go(['shares.py'], r'XBLOCK: 8.*nreg', {'TORCH_LOGS': '+torch._inductor.runtime.triton_heuristics', 'TORCHINDUCTOR_CACHE_DIR': tempfile.mkdtemp(dir=B)})
go(['search.py'], r'fastest: \(64, 128, 64\)[\s\S]*fastest: \(64, 64, 64\)'); go(['auto.py'], r"'C': 128[\s\S]*'C': 128[\s\S]*'C': 64"); go(['layer.py'], r'compiled: 19 launches'); go(['digits.py'], r'sqrt +\[nan'); go(['small_first.py', '32', '64'], r'right True, \d+ us')
print('problems', bad); sys.exit(bool(bad))
