"""Every command that the page prints, cut out of the built page and run as printed, in containers of our own (names and outer limits added), against the output that stands below it. python3 lesson18/check_listings.py"""
import html, os, pathlib, re, shutil, subprocess, sys, time
H = pathlib.Path(__file__).resolve().parent; W = pathlib.Path.home() / 'kb_data/os/review_work/l18/listings'; N = 'os-l18-page'; bad = 0
pres = [html.unescape(re.sub(r'<[^>]+>', '', m)) for m in re.findall(r'<pre class="cn-code[^>]*>(.*?)</pre>', re.split(r'id="t-adv"', (H / '../../index.html').read_text())[0], re.S)]
P = lambda s: next(p for p in pres if s in p)
shutil.rmtree(W, ignore_errors=True); W.mkdir(parents=True); (W / 'results.csv').write_text('0.91\n0.93\n0.89\n'); (W / '.env').write_text('API_KEY=not-a-real-key\n')
for n in ('generated.py', 'filter.py'): (W / n).write_text(P('# ' + n) + '\n')
def sh(cmd, extra=''):
    cmd = cmd.replace('--name loop', '').replace('name=loop', 'name=' + N).replace('rm -f loop', 'rm -f ' + N).replace('docker run', f'docker run --name {N} {extra}')
    r = subprocess.run(['bash', '-c', cmd], cwd=W, capture_output=True, text=True, timeout=60); return (r.stdout + r.stderr).rstrip(), r.returncode
def ok(n, c, seen=''):
    global bad; print('ok  ' if c else 'BAD ', n, '' if c else seen); bad += not c
t = P('tail memory.max'); i = t.index("cpu.max'") + 8; o, _ = sh(t[2:i]); ok('files of the limits', o == t[i:].strip(), o)
t = P('/w/filter.py'); i = t.index('filter.py') + 9; o, _ = sh(t[2:i], '--memory 200m --memory-swap 200m --pids-limit 50 --cpus 1'); ok('filter', o == t[i:].strip(), o)
c = P('$ mkdir box'); o, r = sh(re.sub(r'^\$ ', '', c, flags=re.M)); ok('box', r == 0 and sorted(os.listdir(W / 'box')) == ['generated.py', 'results.csv'], o)
o, r = sh(P('set -o pipefail')); ok('the command of section 9', o == P('$ echo $?\n124').split('\n$ echo')[0] if o[:7] == 'average' and P('$ echo $?\n124').startswith('average') else o == next(p for p in pres if p.startswith('average') and 'Read-only' in p).split('\n$ echo')[0], o); ok('exit code 124', r == 124, r)
t = P('# WRONG: this ends'); g = re.search(r'\$ (timeout .*?True: pass")', t, re.S)[1]; o, r = sh(g, '--memory 200m --memory-swap 200m --pids-limit 50'); time.sleep(2); n, _ = sh('docker ps -q --filter name=loop | wc -l'); ok('timeout around', r in (137, -9) and n == '1', (o, r, n)); sh('docker rm -f loop'); time.sleep(1)
t = next(p for p in pres if 'timeout -k 1 3' in p); g = re.search(r'\$ (docker run.*?True: pass")', t, re.S)[1]; o, r = sh(g, '--memory 200m --memory-swap 200m --pids-limit 50'); n, _ = sh('docker ps -q --filter name=loop | wc -l'); ok('timeout inside', r == 124 and n == '0', (o, r, n))
g = P('docker inspect -f').split('\n')[0][2:].replace('NAME', N)
for want, prog in (('true', """python3 -c "print(len(bytes([1]) * 1_000_000_000))" """), ('false', "timeout -s KILL 2 python3 -c 'while True: pass'")):
    _, r = sh(f'docker run --memory 200m --memory-swap 200m --pids-limit 50 --cpus 1 --network none python:3.13-slim {prog}'); o, _ = sh(g); sh('docker rm -f loop'); ok('137, OOMKilled ' + want, r == 137 and o == want, (r, o))
t = P('# WRONG for code'); g = t[t.index('$ docker') + 2:]; subprocess.run(['bash', '-c', '(sleep 12; docker rm -f ' + N + ') >/dev/null 2>&1 &']); o, r = sh(g, '--memory 3g --memory-swap 3g --cpus 6 --pids-limit 400'); f = next(p for p in pres if p.startswith('average') and 'WORKED\nfill' in p); ok('first run', '\n'.join(l.rstrip() for l in o.split('\n')).startswith(f.strip()), o); ok('file is root\'s', (W / 'results.csv').stat().st_uid == 0)
print('problems', bad); sys.exit(bool(bad))
