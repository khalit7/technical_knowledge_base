"""The second half of lesson 21's runs: copying, a connection that breaks, the morning on a cluster, the live box."""
import pty, select
from measure import *
BIG = 20_000_000
def typed(w, c, command, secs, keys=()):
    """a command in a real terminal for `secs` seconds; keys: (after how many seconds, what is typed). Returns (pid, what it showed)"""
    pid, fd = pty.fork()
    if not pid: os.environ.update(w.env()); os.environ.update(TERM='xterm', HOME='/root'); os.execvp('nsenter', w.cmd(c, 'exec ' + command))
    b, t, K = b'', time.time(), list(keys)
    while time.time() - t < secs:
        if select.select([fd], [], [], .1)[0]:
            try: b += os.read(fd, 65536)
            except OSError: break
        if K and time.time() - t > K[0][0]: os.write(fd, K.pop(0)[1].encode())
    return pid, fd, b.decode(errors='replace').replace('\r\n', '\n')
alive = lambda w: [l.strip() for l in sh("ps -eo args | grep '[p]ython3 train.py' || true").splitlines() if l.startswith('python3')]
steps = lambda: len(open(f'{A}/train.log').read().splitlines()) if os.path.exists(f'{A}/train.log') else 0
def clean(): sh("pkill -u ana -f 'python3 train.py'; pkill -u ana tmux; rm -f %s/train.log; true" % A); time.sleep(.3)
def sftp_loud(w, c):
    """the same sshd, but the program that receives scp's files writes down every request"""
    f = f'/run/world/ssh/{c}.conf'; t = open(f).read().replace('sftp internal-sftp', "sftp /bin/sh -c '/usr/lib/openssh/sftp-server -e -l DEBUG3 2>/tmp/sftp.log'"); open(f, 'w').write(t); w.stop('sshd_' + c); w.procs['sshd_' + c] = p = w.spawn(c, ['/usr/sbin/sshd', '-D', '-e', '-f', f], log=f'{RUN}/log/sshd_{c}.log'); w.wait(c, 22, None, p, 'sshd_' + c)
def files(n, size=4000, d='small'): sh(f'rm -rf /tmp/{d}; mkdir /tmp/{d}'); [open(f'/tmp/{d}/f{i:04}.txt', 'wb').write(os.urandom(size)) for i in range(n)]
def small():
    d = {}
    with world() as w:
        ways = dict(scp='cd /tmp; scp -q -r small cluster:', tar="cd /tmp; tar -cf - small | ssh cluster 'tar -xf -'", rsync='cd /tmp; rsync -a small cluster:')
        def run(n, reps, which=ways):
            files(n); d[str(n)] = {}
            for k in which:
                L = []
                for _ in range(reps): sh(f'rm -rf {A}/small'); o = w.run('laptop', ways[k], timeout=900); assert not o.code, o.err; L.append(round(o.ms)); assert not subprocess.call(['diff', '-rq', '/tmp/small', A + '/small'])
                d[str(n)][k] = sorted(L)
        run(100, 3); run(1000, 3, ['tar', 'rsync'])
        sh('rm -rf /tmp/one; mkdir /tmp/one; head -c 400000 /dev/urandom > /tmp/one/one.bin'); d['one file of 400,000'] = {k: sorted(round(w.run('laptop', c).ms) for _ in range(3)) for k, c in dict(scp='scp -q /tmp/one/one.bin cluster:', rsync='rsync -a /tmp/one/one.bin cluster:').items()}
        d['login'] = sorted(round(w.run('laptop', 'ssh cluster true').ms) for _ in range(3))
        # one file: what scp asks, and how many times it waits
        sftp_loud(w, 'cluster'); files(3); sh(f'rm -rf {A}/small /tmp/sftp.log'); w.run('laptop', ways['scp']); d['requests'] = open('/tmp/sftp.log').read().splitlines()
    save('small', d)
def thousand():
    with world() as w:
        files(1000); sh(f'rm -rf {A}/small'); o = w.run('laptop', 'cd /tmp; scp -q -r small cluster:', timeout=900); save('thousand', dict(scp=round(o.ms), code=o.code, same=subprocess.call(['diff', '-rq', '/tmp/small', A + '/small']) == 0))
def again():
    """the same folder a second time with rsync, one file changed; and a check without copying"""
    d = {}; sent = lambda o: int(re.search(r'Literal data: ([\d,]+)', o.out)[1].replace(',', ''))
    with world() as w:
        sh(f'rm -rf {A}/small'); files(100); c = 'cd /tmp; rsync -a --stats small cluster:'; d['first'] = sent(w.run('laptop', c)); d['second'] = sent(w.run('laptop', c)); open('/tmp/small/f0007.txt', 'ab').write(b'more'); d['one changed'] = sent(w.run('laptop', c + ' -W'))
        d['check, same'] = both(w.run('laptop', 'cd /tmp; rsync -anc --out-format=%n small cluster:')); sh(f'echo x >> {A}/small/f0003.txt'); d['check, one differs'] = both(w.run('laptop', 'cd /tmp; rsync -anc --out-format=%n small cluster:'))
    save('again', d)
def cut():
    d = {}; size = lambda: os.path.getsize(f'{A}/model.bin') if os.path.exists(f'{A}/model.bin') else None
    with world() as w:
        w.delay(ONE_WAY, rate='100mbit'); sh(f'head -c {BIG} /dev/urandom > /tmp/model.bin'); stats = "| grep -E 'Literal|Matched|Total bytes sent'"
        left = lambda: sh(f'ls -la {A} | grep model || true').splitlines(); gone = lambda: sh(f'rm -f {A}/model.bin {A}/.model*')
        for k, c in dict(scp='scp /tmp/model.bin cluster:', rsync='rsync -a /tmp/model.bin cluster:', partial='rsync -a --partial /tmp/model.bin cluster:').items(): gone(); o = w.run('laptop', 'timeout -s INT 2.8 ' + c); time.sleep(.6); d['stopped ' + k] = dict(both(o), left=left(), size=size())
        d['sums before'] = [w.run('laptop', 'sha256sum /tmp/model.bin').out, w.run('laptop', 'ssh cluster sha256sum model.bin').out]
        shutil.copy(f'{A}/model.bin', '/tmp/part.bin'); o = w.run('laptop', 'rsync -a --partial --append-verify --stats /tmp/model.bin cluster:'); d['goes on'] = dict(both(o), size=size()); d['sums after'] = [w.run('laptop', 'sha256sum /tmp/model.bin').out, w.run('laptop', 'ssh cluster sha256sum model.bin').out]
        shutil.copy('/tmp/part.bin', f'{A}/model.bin'); shutil.chown(f'{A}/model.bin', 'ana', 'ana'); o = w.run('laptop', 'rsync -a --partial --stats /tmp/model.bin cluster:'); d['goes on, without append'] = dict(both(o), size=size(), same=subprocess.call(['cmp', '/tmp/model.bin', f'{A}/model.bin']) == 0)
        gone(); d['whole'] = sorted(round((gone(), w.run('laptop', 'rsync -a /tmp/model.bin cluster:').ms)[1]) for _ in range(3))
        # the line itself is cut, nobody says goodbye
        gone(); p = w.spawn('laptop', 'rsync -a --partial --append-verify --timeout=4 /tmp/model.bin cluster:', log='/tmp/t'); time.sleep(2.8); w.cut(); p.wait(40); d['line cut'] = dict(code=p.returncode, err=open('/tmp/t').read(), size=size(), left=left()); w.mend(); end(w); o = w.run('laptop', 'rsync -a --partial --append-verify --stats /tmp/model.bin cluster:'); d['line cut, again'] = dict(both(o), size=size(), left=left(), same=subprocess.call(['cmp', '/tmp/model.bin', f'{A}/model.bin']) == 0)
    save('cut', d)
def breaks():
    d = {}
    def after(w, secs=3, a=None): a = steps() if a is None else a; time.sleep(secs); return dict(steps_then=a, steps_later=steps(), alive=len(alive(w)), seconds=secs)
    def tree(): return sh("ps -eo pid,ppid,user,args | grep -E '[s]shd|[t]mux|[p]ython3 train|bash' | grep -v grep")
    with world() as w:
        for k, c in {'with a terminal': "ssh -t cluster 'python3 train.py'", 'without': "ssh cluster 'python3 train.py'"}.items():
            clean(); pid, fd, seen = typed(w, 'laptop', c, 5.5); tr = tree(); os.kill(pid, 9); n = steps(); os.waitpid(pid, 0); os.close(fd); end(w); d[k] = dict(seen=seen, tree=tr, **after(w, a=n))
        clean(); pid, fd, seen = typed(w, 'laptop', "ssh -t cluster tmux new-session -s train 'python3 train.py'", 5.5); d['tree tmux'] = tree(); os.kill(pid, 9); n = steps(); os.waitpid(pid, 0); os.close(fd); end(w); d['tmux'] = dict(seen=seen[-600:], tree=tree(), **after(w, a=n))
        d['tmux ls'] = both(w.run('laptop', 'ssh cluster tmux ls')); d['screen'] = both(w.run('laptop', 'ssh cluster tmux capture-pane -p -t train')); pid, fd, seen = typed(w, 'laptop', 'ssh -t cluster tmux attach -t train', 5, [(3.5, '\x02d')]); os.waitpid(pid, 0); d['attach'] = seen; d['after detach'] = after(w)
        # a shell first, then the program typed into it, as a person does it
        clean(); pid, fd, seen = typed(w, 'laptop', 'ssh cluster', 6, [(2.5, 'python3 train.py\n')]); os.kill(pid, 9); os.waitpid(pid, 0); os.close(fd); end(w); time.sleep(1.5); d['typed in a shell'] = dict(seen=seen, **after(w))
        clean(); d['nohup start'] = both(go(w, 'laptop', "ssh cluster 'nohup python3 train.py >train.out 2>&1 &'")); end(w); time.sleep(1); d['nohup'] = after(w)
        # the line is cut: nobody tells the machine
        clean(); pid, fd, seen = typed(w, 'laptop', "ssh -t cluster 'python3 train.py'", 5.5); w.cut(); time.sleep(1); d['line cut'] = after(w, 10); os.kill(pid, 9); os.waitpid(pid, 0); os.close(fd); end(w); w.mend()
    save('breaks', d)
def quiet():
    """a router that forgets quiet connections after 5 s; a line that is cut: with and without signs of life"""
    d = {}
    with world() as w:
        w.nat_idle(5); c = "cluster 'sleep 8; echo done'"; d['quiet'] = both(w.run('laptop', 'timeout 25 ssh ' + c)); end(w); d['quiet, signs of life'] = both(w.run('laptop', 'timeout 25 ssh -o ServerAliveInterval=2 ' + c)); end(w); w.nat_idle(7200)
        def cutline(o, limit):
            p = w.spawn('laptop', f'timeout {limit} ssh {o} cluster "sleep 100"'); time.sleep(3); w.cut(); t = time.time(); p.wait(); r = dict(code=p.returncode, err=p.stderr.read(), after=round(time.time() - t, 1)); w.mend(); end(w); return r
        d['cut, signs of life 2 x 3'] = [cutline('-o ServerAliveInterval=2 -o ServerAliveCountMax=3', 40) for _ in range(3)]; d['cut'] = cutline('', 30)
        d['idle packets'] = None; cap = w.capture('laptop', filt='tcp port 22'); w.run('laptop', "ssh -o ServerAliveInterval=2 jump 'sleep 7'"); d['idle packets'] = [short(r) for r in cap.stop()][-14:]
    save('quiet', d)
CONFIG = '''Host jump
  HostName jump.test
Host cluster
  HostName 10.0.0.50
  ProxyJump jump
Host *
  User ana
  IdentityFile ~/.ssh/id_ed25519
  IdentitiesOnly yes
  ControlMaster auto
  ControlPath ~/.ssh/cm-%C
  ControlPersist 12h
  ServerAliveInterval 30
'''
def morning():
    d = {'config': CONFIG}
    with world() as w:
        clean(); open(f'{SSH}/config', 'w').write(CONFIG); sh(f'rm -rf /root/project {A}/project; mkdir /root/project; cp /mine/train.py /mine/notebook.py /root/project/'); C = []
        nb = "python3 notebook.py"
        cap = w.capture('laptop', filt='port 22 or port 53')
        for c in ('ssh cluster true', 'rsync -a project cluster:', 'ssh cluster "cd project; tmux new-session -d -s train \'python3 -u train.py 2>&1 | tee run.log\'"', f'ssh cluster "cd project; tmux new-session -d -s notebook \'{nb}\'"', 'ssh -O forward -L 127.0.0.1:8888:127.0.0.1:8888 cluster', 'curl -sS http://127.0.0.1:8888', 'ssh cluster tmux ls'):
            o = go(w, 'laptop', 'cd /root; ' + c); C.append(dict(cmd=c, **both(o))); time.sleep(.6)
        rows = cap.stop(); d['connections'] = sum(r['what'] == 'SYN' for r in rows); d['logins'] = [sum('Accepted publickey' in l for l in w.log('sshd_' + c).splitlines()) for c in ('jump', 'cluster')]
        pid, fd, seen = typed(w, 'laptop', 'ssh -t cluster tmux attach -t train', 3.5, [(2.5, '\x02d')]); os.waitpid(pid, 0); d['attach'] = seen[-900:]; d['commands'] = C; d['run.log'] = open(f'{A}/project/run.log').read()[-200:]
        go(w, 'laptop', 'ssh -O exit cluster'); go(w, 'laptop', 'ssh -O exit jump'); a = steps() or len(open(f'{A}/project/train.log').read().splitlines()); time.sleep(3); d['after exit'] = dict(curl=both(w.run('laptop', 'curl -sS http://127.0.0.1:8888')), ls=both(go(w, 'laptop', 'ssh cluster tmux ls')), steps=[a, len(open(f'{A}/project/train.log').read().splitlines())])
        go(w, 'laptop', 'ssh -O exit cluster'); go(w, 'laptop', 'ssh -O exit jump'); clean()
    # does a tunnel count as work for ControlPersist?
    with world(THREE.replace('12h', '3')) as w:
        notebook(w); go(w, 'laptop', 'ssh cluster true'); d['forward'] = both(go(w, 'laptop', 'ssh -O forward -L 8888:127.0.0.1:8888 cluster')); d['at once'] = both(w.run('laptop', 'curl -sS http://127.0.0.1:8888')); time.sleep(5); d['5 s later'] = both(w.run('laptop', 'curl -sS http://127.0.0.1:8888')); d['check'] = both(w.run('laptop', 'ssh -O check cluster')); end(w)
        go(w, 'laptop', 'ssh cluster true'); t = go(w, 'laptop', 'timeout 8 ssh -f -N -L 8888:127.0.0.1:8888 cluster'); d['-f -N with a first login open'] = both(t); d['its page'] = both(w.run('laptop', 'curl -sS http://127.0.0.1:8888')); time.sleep(5); d['its page 5 s later'] = both(w.run('laptop', 'curl -sS http://127.0.0.1:8888')); end(w)
        notebook(w, 'laptop', text='old', name='old'); go(w, 'laptop', 'ssh cluster true'); d['forward, port taken'] = both(go(w, 'laptop', 'ssh -O forward -L 127.0.0.1:8888:127.0.0.1:8888 cluster')); end(w)
    save('morning', d)
def box():
    """every setting of the live box: where the two programs are, where ssh logs in, the address in the command, is the port free"""
    d = {}; T = dict(a=('cluster', '127.0.0.1', 'the notebook, cluster 127.0.0.1'), b=('cluster', '10.0.0.50', 'the notebook, cluster 10.0.0.50'), c=('jump', '127.0.0.1', 'the notebook, jump host 127.0.0.1'), d=('laptop', '127.0.0.1', 'the page of the laptop'))
    with world() as w:
        for k, (c, ad, text) in T.items():
            notebook(w, c, where=ad, text=text, name='nb')
            for to in ('jump', 'cluster'):
                for mid in ('127.0.0.1', '10.0.0.50'):
                    for port in ('free', 'taken'):
                        way, ear, eye = ('R', to, 'cluster') if k == 'd' else ('L', 'laptop', 'laptop'); P = 8888
                        if port == 'taken': notebook(w, ear, port=9000, text='another program', name='old')
                        L = 9000; cmd = f'ssh -N -{way} {L}:{mid}:8888 {to}'; p = w.spawn('laptop', cmd, log='/tmp/t'); q = time.time()
                        while time.time() - q < 4 and p.poll() is None:
                            if 'Address already' in open('/tmp/t').read() or 'failed' in open('/tmp/t').read() or f':{L} ' in w.run(ear, 'ss -Hltn').out and port == 'free': break
                            time.sleep(.05)
                        time.sleep(.3); o = w.run(eye, f'curl -sS -m 6 http://127.0.0.1:{L}'); time.sleep(.3); d[' '.join((k, to, mid, port))] = dict(cmd=cmd, page=o.out.strip() or o.err.strip(), ssh=open('/tmp/t').read().strip().splitlines(), ms=round(o.ms)); end(w)
                        if port == 'taken': w.stop('old')
    save('box', d)
MORE = dict(again=again, small=small, thousand=thousand, cut=cut, breaks=breaks, quiet=quiet, morning=morning, box=box)
