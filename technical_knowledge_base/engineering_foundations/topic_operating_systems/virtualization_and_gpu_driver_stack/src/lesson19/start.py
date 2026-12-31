"""start.py N: in our virtual machine: milliseconds from the start command to the first line of the same small program, as a plain process and in a container (runc, without Docker). Middle of N starts."""
import json, os, statistics as S, subprocess, sys, time
os.makedirs('/tmp/b/rootfs/proc', exist_ok=True); os.makedirs('/tmp/b/rootfs/dev', exist_ok=True); subprocess.run('gcc -O2 -static -o /tmp/hello hello.c; cp /tmp/hello /tmp/b/rootfs/; cd /tmp/b; rm -f config.json; runc spec;', shell=True, check=True)
c = json.load(open('/tmp/b/config.json')); c['process']['args'] = ['/hello']; c['process']['terminal'] = False; json.dump(c, open('/tmp/b/config.json', 'w'))
kinds = {'process': ['/tmp/hello'], 'container': ['runc', 'run', '-b', '/tmp/b', 'c1']}
R = {k: [] for k in kinds}; n = int(sys.argv[1])
for r in range(n):
    for k, cmd in kinds.items():
        t = time.perf_counter(); p = subprocess.Popen(cmd, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.STDOUT); buf = b''
        while b'up' not in buf:
            x = os.read(p.stdout.fileno(), 4096)
            if not x: sys.exit(k + ' ended: ' + buf.decode(errors='replace')[-600:])
            buf += x
        R[k].append((time.perf_counter() - t) * 1000)
        if k == 'container': subprocess.run(['runc', 'kill', 'c1', 'KILL'])
        else: p.kill()
        p.wait()
        if k == 'container': subprocess.run(['runc', 'delete', '-f', 'c1'], capture_output=True)
for k, v in R.items(): v.sort(); print(f'{k}: {S.median(v):.1f} ms ({v[len(v)//10]:.1f} to {v[-1-len(v)//10]:.1f}, {len(v)} starts)')
