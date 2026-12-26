"""Round 1's runs: the commands of sections 1, 2, 3 and 8 typed in order with the three lines in the config file; the life of a tunnel; after a break; a closed window."""
from measure2 import *
L8 = 'http://127.0.0.1:8888'; PAGE = 'the notebook of the cluster machine'
def window(w, command, during, secs=2.5):
    """a command in a window of its own (a real terminal): `during()` runs meanwhile, then Ctrl-C. Returns what the window showed, and whether it was still running"""
    pid, fd, a = typed(w, 'laptop', command, secs); r = during(); time.sleep(.5); b = b''
    while select.select([fd], [], [], .3)[0]:
        try: b += os.read(fd, 65536)
        except OSError: break
    alive = os.waitpid(pid, os.WNOHANG)[0] == 0
    if alive: os.write(fd, b'\x03'); os.waitpid(pid, 0)
    os.close(fd); time.sleep(.3); return dict(cmd=command, shown=(a + b.decode(errors='replace')).replace('\r\n', '\n').strip(), still_running=alive, result=r)
def walk():
    D = []; curl = lambda w, u=L8: both(w.run('laptop', f'curl -sS -m 8 {u}'))
    with world(THREE) as w:
        def do(c): o = go(w, 'laptop', c, timeout=60); D.append(dict(cmd=c, **both(o))); return o
        f = open(f'{SSH}/config').read(); open(f'{SSH}/config', 'w').write(f.replace(THREE, '')); notebook(w); notebook(w, where='10.0.0.50', port=8890, text='the dashboard of the cluster machine', name='dash')
        do('curl -sS ' + L8); do('ssh -M -S ~/.ssh/first -f -N cluster'); do('ssh -S ~/.ssh/first cluster hostname'); do('ssh -S ~/.ssh/first -O exit cluster')
        open(f'{SSH}/config', 'w').write(f); do('ssh cluster hostname'); do('ssh cluster hostname'); do('ssh -O check cluster'); do('ssh -O exit cluster')
        # section 2: the first tunnel is also the first command of the day
        do('ssh -f -N -L 8888:127.0.0.1:8888 cluster'); do('curl -sS ' + L8); do('ssh -f -N -L 9000:127.0.0.1:8888 cluster'); do('curl -sS http://127.0.0.1:9000'); do('ssh -f -N -L 9100:10.0.0.50:8890 jump'); do('curl -sS http://127.0.0.1:9100')
        do("ss -ltnp"); do('ssh -O cancel -L 8888:127.0.0.1:8888 cluster'); do('curl -sS ' + L8); do('curl -sS http://127.0.0.1:9000'); do('ssh -O cancel -L 9000:127.0.0.1:8888 cluster'); do('ssh -O cancel -L 9100:10.0.0.50:8890 jump'); do('ss -Hltn')
        # section 3: the notebook is not running
        w.stop('nb'); do('ssh -f -N -L 8888:127.0.0.1:8888 cluster'); do('curl -sS ' + L8); do('ssh -O cancel -L 8888:127.0.0.1:8888 cluster')
        D.append(window(w, 'ssh -o ControlPath=none -N -L 8888:127.0.0.1:8888 cluster', lambda: curl(w))); do('curl -sS ' + L8); do('ssh cluster curl -sS ' + L8); notebook(w); do('ssh cluster curl -sS ' + L8)
        # the port on my side is taken
        notebook(w, 'laptop', text="an old notebook on Ana's own laptop", name='old'); do('ssh -f -N -L 8888:127.0.0.1:8888 cluster'); do('curl -sS ' + L8); do('ssh -O cancel -L 8888:127.0.0.1:8888 cluster'); do('ssh -O forward -L 127.0.0.1:8888:127.0.0.1:8888 cluster')
        do('ssh -O forward -L 127.0.0.1:9001:127.0.0.1:8888 cluster'); do('curl -sS http://127.0.0.1:9001')
        # for the Advanced tab
        do('ssh -f -N -o ExitOnForwardFailure=yes -L 127.0.0.1:8888:127.0.0.1:8888 cluster'); do('ssh -f -N -L 127.0.0.1:8888:127.0.0.1:8888 cluster'); d2 = sh("ps -eo args | grep '^ssh -f -N -L 127' || true"); D.append(dict(cmd='left in the background', shown=d2)); sh("pkill -f '^ssh -f -N -L 127'; true"); do('ssh -O check cluster'); w.stop('old')
        # section 5
        notebook(w, 'laptop', text="the page on Ana's laptop", port=9000, name='mine'); do('ssh -f -N -R 7000:127.0.0.1:9000 cluster'); time.sleep(.5); do('ssh cluster curl -sS http://127.0.0.1:7000'); do('ssh -f -N -D 1080 jump'); do('curl -sS --proxy socks5h://127.0.0.1:1080 http://10.0.0.50:8890'); do('ssh -O cancel -R 7000:127.0.0.1:9000 cluster'); do('ssh cluster curl -sS http://127.0.0.1:7000'); do('ssh -O cancel -D 1080 jump')
        # section 7: does tmux live after a log-out? and a training that writes a file as well
        clean(); do("""ssh cluster "tmux new-session -d -s try 'sleep 600'\""""); do('ssh -O exit cluster'); do('ssh cluster tmux ls'); clean()
        pid, fd, seen = typed(w, 'laptop', """ssh -t cluster "tmux new-session -s train 'python3 -u train.py 2>&1 | tee run.log'\"""", 4); os.kill(pid, 9); os.waitpid(pid, 0); os.close(fd); time.sleep(2); D.append(dict(cmd='tee', log=open(f'{A}/run.log').read())); do('ssh cluster "tmux new-session -d -s train true"'); do('ssh cluster tmux kill-session -t train'); time.sleep(.5); D.append(dict(cmd='after kill-session', alive=len(alive(w)))); do('ssh -O exit cluster'); do('ssh -O exit jump'); clean()
        # section 8, with the notebook in tmux
        w.stop('nb'); clean(); open(f'{SSH}/config', 'w').write(CONFIG); sh(f'rm -rf /root/project {A}/project; mkdir /root/project; cp /mine/train.py /mine/notebook.py /root/project/')
        for c in ('ssh cluster true', 'cd ~; rsync -a project cluster:', 'ssh cluster "cd project; tmux new-session -d -s train \'python3 -u train.py 2>&1 | tee run.log\'"', 'ssh cluster "cd project; tmux new-session -d -s notebook \'python3 notebook.py\'"', 'ssh -O forward -L 127.0.0.1:8888:127.0.0.1:8888 cluster', 'curl -sS ' + L8): do(c); time.sleep(.6)
        pid, fd, seen = typed(w, 'laptop', 'ssh -t cluster tmux attach -t notebook', 3.5, [(2.5, '\x02d')]); os.waitpid(pid, 0); D.append(dict(cmd='attach notebook', shown=seen[-1500:])); do('ssh -O exit cluster'); do('ssh -O exit jump'); clean(); end(w)
    save('walk', D)
def life():
    d = {}
    with world() as w:
        # without the three lines: Ctrl-C ends the tunnel; with a target where nobody listens it starts just the same
        d['start, nobody there'] = both(go(w, 'laptop', 'ssh -f -N -L 8888:127.0.0.1:8888 cluster')); end(w); notebook(w)
        d['window'] = window(w, 'ssh -N -L 8888:127.0.0.1:8888 cluster', lambda: both(w.run('laptop', 'curl -sS ' + L8))); d['after ctrl-c'] = both(w.run('laptop', 'curl -sS ' + L8))
        d['try it'] = window(w, "ssh -N -L 9000:127.0.0.1:8899 cluster", lambda: both(w.run('laptop', 'curl -sS http://127.0.0.1:9000')))
        # python's own small web server as a stand-in for the reader
        p = w.spawn('laptop', "ssh -t cluster 'python3 -m http.server 8899 --bind 127.0.0.1 -d $(mktemp -d)'", log='/tmp/t2'); time.sleep(3.5); d['http.server'] = both(w.run('cluster', 'curl -sS http://127.0.0.1:8899')); p.kill(); end(w); sh("pkill -u ana -f http.server; true")
        files(100); w.run('laptop', 'cd /tmp; rsync -a small cluster:'); d['anci same'] = both(w.run('laptop', 'cd /tmp; rsync -anci small cluster:')); sh(f'echo x >> {A}/small/f0003.txt'); d['anci'] = both(w.run('laptop', 'cd /tmp; rsync -anci small cluster:')); d['anci ls'] = sh(f'ls -l {A}/small/f0003.txt')
        clean(); d['crash'] = both(go(w, 'laptop', '''ssh cluster "tmux new-session -d -s t 'python3 -c 1/0 2>&1 | tee run.log'; sleep 1; tmux ls; tail -1 run.log"''')); clean()
        # who may use the door
        sh('id ben >/dev/null 2>&1 || useradd -m -s /bin/bash ben'); go(w, 'laptop', 'ssh -M -S /tmp/door -f -N cluster'); sh('chmod 777 /tmp/door'); d['ben at the door'] = both(w.run('laptop', as_user('ben', 'ssh -F /dev/null -o BatchMode=yes -S /tmp/door ana@10.0.0.50 id'))); end(w)
        clean(); p = w.spawn('laptop', 'exec ssh cluster sleep 611'); time.sleep(3); p.kill(); end(w); time.sleep(4); d['silent program without -t'] = sh("ps -eo user,args | grep '[s]leep 611' | grep -v ssh || true"); sh('pkill -u ana -x sleep || true')
    save('life', d)
def afterbreak():
    d = {}
    with world(THREE) as w:
        # the shared login is killed: its door is left behind
        go(w, 'laptop', 'ssh cluster true'); pid = re.search(r'pid=(\d+)', w.run('laptop', 'ssh -O check cluster').err)[1]; os.kill(int(pid), 9); time.sleep(.5); d['door left'] = w.run('laptop', 'ls ~/.ssh').out; d['next after a kill'] = both(go(w, 'laptop', 'ssh cluster hostname')); end(w)
        go(w, 'laptop', 'ssh -O exit cluster'); go(w, 'laptop', 'ssh -O exit jump'); go(w, 'laptop', 'ssh cluster true'); w.cut(); d['line cut, next command, 12 s'] = both(go(w, 'laptop', 'timeout 12 ssh cluster hostname')); d['line cut, -O exit'] = both(go(w, 'laptop', 'timeout 12 ssh -O exit cluster')); d['-O check then'] = w.run('laptop', 'ssh -O check cluster').code; w.mend(); time.sleep(.5); d['next command'] = both(go(w, 'laptop', 'timeout 20 ssh cluster hostname')); end(w)
        # closing only the window while the login is shared: does the training end?
        time.sleep(1); clean(); go(w, 'laptop', 'ssh cluster true')
        for k, c in (('window, -t', 'ssh -t cluster python3 train.py'), ('window, no -t', 'ssh cluster python3 train.py')):
            clean(); pid, fd, seen = typed(w, 'laptop', c, 4); os.kill(pid, 9); os.waitpid(pid, 0); os.close(fd); a = steps(); time.sleep(4); d[k] = dict(at_kill=a, later=steps(), alive=len(alive(w)), login=w.run('laptop', 'ssh -O check cluster').code)
        clean(); end(w)
    with world(THREE + '  ServerAliveInterval 2\n') as w:
        go(w, 'laptop', 'ssh cluster true'); w.cut(); time.sleep(9); d['alive: check after 9 s'] = both(w.run('laptop', 'ssh -O check cluster')); w.mend(); time.sleep(.5); d['alive: next command'] = both(go(w, 'laptop', 'timeout 20 ssh cluster hostname')); end(w)
    save('afterbreak', d)
def round2():
    d = {}
    with world(THREE) as w:
        # an open connection through a tunnel that is cancelled; whose tunnel ends with which login
        notebook(w); notebook(w, where='10.0.0.50', port=8890, text='dash', name='dash'); go(w, 'laptop', 'ssh -f -N -L 8888:127.0.0.1:8888 cluster'); go(w, 'laptop', 'ssh -f -N -L 9100:10.0.0.50:8890 jump')
        p = w.spawn('laptop', f"""{PY} -c "import socket,time; s=socket.create_connection(('127.0.0.1',8888)); time.sleep(3); s.sendall(b'GET / HTTP/1.0\\r\\n\\r\\n'); print(s.makefile().read())" """, log='/tmp/t'); time.sleep(1.5); go(w, 'laptop', 'ssh -O cancel -L 8888:127.0.0.1:8888 cluster'); d['new after cancel'] = both(w.run('laptop', 'curl -sS ' + L8)); p.wait(); d['open before cancel'] = open('/tmp/t').read()
        go(w, 'laptop', 'ssh -f -N -L 8888:127.0.0.1:8888 cluster'); go(w, 'laptop', 'ssh -O exit cluster'); time.sleep(.3); d['exit cluster'] = [w.run('laptop', 'curl -sS ' + L8).code, w.run('laptop', 'curl -sS http://127.0.0.1:9100').code]
        go(w, 'laptop', 'ssh -f -N -L 8888:127.0.0.1:8888 cluster'); go(w, 'laptop', 'ssh -O exit jump'); time.sleep(.5); d['exit jump'] = [w.run('laptop', 'curl -sS ' + L8).code, w.run('laptop', 'curl -sS http://127.0.0.1:9100').code, w.run('laptop', 'ssh -O check cluster').code]; end(w)
        # files that are only there; python's output into a pipe, without and with -u
        files(10); w.run('laptop', 'cd /tmp; rsync -a small cluster:'); sh(f'echo x > {A}/small/extra.txt'); d['only there'] = both(w.run('laptop', 'cd /tmp; rsync -anci small cluster:'))
        open(f'{A}/plain.py', 'w').write('import time\nfor i in range(60): print("step", i + 1); time.sleep(1)\n')
        for u in ('', '-u '):
            clean(); go(w, 'laptop', f"""ssh cluster "tmux new-session -d -s t 'python3 {u}plain.py 2>&1 | tee run.log'\""""); time.sleep(4); go(w, 'laptop', 'ssh cluster tmux kill-session -t t'); time.sleep(.5); d['log ' + (u or 'without -u')] = open(f'{A}/run.log').read()
        clean(); end(w)
    save('round2', d)
def lastcheck():
    # which window holds the login? closed = the terminal goes away, as when a window is closed
    d = {}
    def close(pid, fd):
        os.close(fd); time.sleep(1.5)
        try: os.kill(pid, 9)
        except OSError: pass
        os.waitpid(pid, 0)
    def left(w): return {h: both(go(w, 'laptop', 'ssh -O check ' + h)) for h in ('cluster', 'jump')}
    T_, X = 'ssh -t cluster python3 train.py', "ssh -t cluster tmux new-session -s train python3 train.py"
    for k, before, c, keys in (('window made the login', None, T_, ()), ('ssh cluster true first', 'ssh cluster true', T_, ()), ('window made the login, tmux', None, X, ()), ('window made the login, command finished', None, 'ssh cluster hostname', ()), ('window made the login, tunnel with -f', None, 'ssh -f -N -L 8888:127.0.0.1:8888 cluster', ()), ('Ctrl-C, window made the login', None, 'ssh cluster sleep 50', [(5, '\x03')]), ('Ctrl-C, ssh cluster true first', 'ssh cluster true', 'ssh cluster sleep 50', [(5, '\x03')])):
        with world(THREE) as w:
            clean()
            if before: go(w, 'laptop', before)
            pid, fd, seen = typed(w, 'laptop', 'bash --norc -i', 6.5, [(.5, c + '\n')] + list(keys)); r = dict(cmd=c, seen=seen[-300:], open=left(w))
            if not keys: close(pid, fd)
            a = steps(); r['after'] = left(w); time.sleep(2); r['steps'] = [a, steps()]; r['alive'] = len(alive(w)); d[k] = r
            if keys: close(pid, fd)
            end(w); clean()
    # a line that is silently dead: what does -O check say?
    with world(THREE) as w:
        go(w, 'laptop', 'ssh cluster true'); w.cut(); time.sleep(5); d['line cut, check'] = left(w); d['line cut, a command'] = both(go(w, 'laptop', 'timeout 10 ssh cluster hostname')); d['line cut, check again'] = left(w); w.mend(); end(w)
    with world(THREE) as w: d['uptime works'] = ' up ' in go(w, 'laptop', 'ssh cluster uptime').out; end(w)
    save('lastcheck', d)
def onefile():
    # one file of 400,000 bytes with scp: which bursts leave the laptop, and when (a login of its own, 80 ms there and back)
    with world() as w:
        sh('head -c 400000 /dev/urandom > /tmp/x.bin'); cap = w.capture('laptop', filt='tcp port 22'); o = w.run('laptop', 'scp -q /tmp/x.bin cluster:'); R = [r for r in cap.stop() if r.get('data')]; b = []
        for r in R:
            if b and b[-1]['from'] == r['frm'] and r['t'] - b[-1]['last'] < 20: b[-1]['bytes'] += r['data']; b[-1]['last'] = r['t']
            else: b.append({'at': r['t'], 'from': r['frm'], 'bytes': r['data'], 'last': r['t']})
    save('onefile', dict(ms=round(o.ms), end=R[-1]['t'], bursts=[x for x in b if x['bytes'] > 0]))
MORE3 = dict(onefile=onefile, lastcheck=lastcheck, round2=round2, walk=walk, life=life, afterbreak=afterbreak)
