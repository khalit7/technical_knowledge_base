"""Every run of lesson 21, inside the course's sealed container (run.sh). Each function writes out/<name>.json. Nothing leaves the container; every key is made there and thrown away with it.
Ana's laptop works as root with /root/.ssh (the page writes ~/.ssh). All computers share one file system, so jump host and cluster machine share /home/ana and /tmp: a run uses tmux on the cluster machine only."""
import json, os, re, shlex, shutil, statistics as st, subprocess, sys, time
from netw import *
import ssh_world
SSH, A, NB = '/root/.ssh', '/home/ana', '/run/world/nb'
def save(name, d): json.dump(d, open(f'/out/{name}.json', 'w'), indent=1); print(f'-- {name}'); print(json.dumps(d, indent=1)[:15000])
def both(o): return dict(out=o.out.rstrip(), err=o.err.rstrip(), code=o.code, ms=round(o.ms))
def as_user(u, c): return f"setpriv --reuid {u} --regid {u} --clear-groups env HOME=/home/{u} {c}"
THREE = '  ControlMaster auto\n  ControlPath ~/.ssh/cm-%C\n  ControlPersist 12h\n'
def world(more='', **k):
    """laptop, jump host, cluster machine, as in lesson 20; `more`: lines at the end of the config file, in its part Host *"""
    w = World('jump', 'cluster', **k); sh(f'rm -rf {SSH}/cm* {SSH}/first* {NB} /tmp/tmux-*; mkdir -p {NB}; chmod 755 {NB}; cp /mine/notebook.py /mine/train.py {NB}/; cp /mine/train.py {A}/; chown ana:ana {A}/train.py; rm -f {A}/train.log')
    ssh_world.setup(w); open(f'{SSH}/config', 'w').write(ssh_world.CONFIG + more); w.run('laptop', 'dig jump.test'); return w
def go(w, c, command, **k):
    """like w.run, for commands that leave a program behind (it would hold the pipe open)"""
    o = w.run(c, f'{{ {command} ; }} >/tmp/o 2>/tmp/e </dev/null', **k); o.out, o.err = open('/tmp/o').read(), open('/tmp/e').read(); return o
def notebook(w, c='cluster', where='127.0.0.1', port=8888, text='the notebook of the cluster machine', word='', name='nb'):
    if name in w.procs: w.stop(name)
    w.procs[name] = p = w.spawn(c, as_user('ana', f"{PY} -I {NB}/notebook.py {where} {port} {shlex.quote(text)} {word}"), log=f'{RUN}/log/{name}.log')
    if where[0] != '/': w.wait(c, port, None, p, name)
    else:
        while 'listening' not in w.log(name): time.sleep(.05)
def end(w, c='laptop'):
    """stops every ssh that still runs on the laptop (only this computer's: by its network)"""
    me = os.readlink(f'/proc/{w.pid[c]}/ns/net')
    for p in filter(str.isdigit, os.listdir('/proc')):
        try:
            if os.readlink(f'/proc/{p}/ns/net') == me and open(f'/proc/{p}/comm').read().strip() == 'ssh': os.kill(int(p), 15)
        except OSError: pass
    time.sleep(.3)
short = lambda r: dict(t=r['t'], frm=r['frm'], to=r['to'], data=r.get('data', 0), what=r['what'])

def channel():
    d = {}
    with world() as w:
        for n, c in (('new jump', 'ssh jump true'), ('new cluster', 'ssh cluster true')): d[n] = sorted(round(w.run('laptop', c).ms) for _ in range(5))
        go(w, 'laptop', 'ssh -M -S ~/.ssh/first-jump -f -N jump'); d['open'] = both(go(w, 'laptop', 'ssh -M -S ~/.ssh/first -f -N cluster'))
        for n, f in (('jump', 'first-jump'), ('cluster', 'first')): d['channel ' + n] = sorted(round(w.run('laptop', f'ssh -S ~/.ssh/{f} {n} true').ms) for _ in range(5))
        d['by hand'] = both(w.run('laptop', 'ssh -S ~/.ssh/first cluster hostname'))
        cap = w.capture('laptop', filt='tcp port 22'); w.run('laptop', 'ssh -S ~/.ssh/first-jump jump hostname'); d['packets'] = [short(r) for r in cap.stop()]
        cap = w.capture('jump', dev='inside', filt='tcp port 22 and host 10.0.0.50'); w.run('laptop', 'ssh -S ~/.ssh/first cluster hostname'); d['connections inside'] = sum(r['what'] == 'SYN' for r in cap.stop())
        d['tcp on laptop'] = w.run('laptop', 'ss -Htn state established').out.splitlines(); d['log'] = [l for l in w.log('sshd_jump').splitlines() if 'Accepted' in l].__len__(); d['check'] = both(w.run('laptop', 'ssh -S ~/.ssh/first -O check cluster')); d['socket'] = w.run('laptop', 'ls -l ~/.ssh/first').out
        w.close()
    save('channel', d)
def config():
    """the same with three lines in the config file; what happens when the first login ends"""
    d = {'lines': THREE}
    with world(THREE) as w:
        d['ten'] = [round(go(w, 'laptop', 'ssh cluster hostname').ms) for _ in range(10)]; d['check'] = both(w.run('laptop', 'ssh -O check cluster')); d['ls'] = w.run('laptop', f'ls -l {SSH}').out
        a = [w.spawn('laptop', 'ssh cluster sleep 30') for _ in range(2)]; time.sleep(1.5); t = time.time(); d['exit'] = both(w.run('laptop', 'ssh -O exit cluster')); d['others'] = [dict(code=p.wait(20), err=p.stderr.read(), ms=round((time.time() - t) * 1000)) for p in a]
        d['after'] = both(w.run('laptop', 'ssh -O check cluster'))
        go(w, 'laptop', 'ssh cluster true'); a = [w.spawn('laptop', 'ssh cluster sleep 40') for _ in range(9)]; time.sleep(2); o = go(w, 'laptop', 'ssh cluster hostname'); d['tenth'] = both(o); a.append(w.spawn('laptop', 'ssh cluster sleep 40')); time.sleep(1); o = go(w, 'laptop', 'ssh cluster hostname'); d['eleventh'] = both(o); end(w)
    with world(THREE.replace('  ControlPersist 12h\n', '')) as w:
        t = time.time(); p = w.spawn('laptop', 'ssh cluster sleep 2'); time.sleep(1.9); q = w.spawn('laptop', 'ssh cluster sleep 5'); p.wait(); a = time.time() - t; q.wait(); d['without persist'] = dict(first_ends=round(a, 1), second_ends=round(time.time() - t, 1), codes=[p.returncode, q.returncode], left=w.run('laptop', 'ssh -O check cluster').code)
        end(w)
    with world(THREE.replace('12h', '3')) as w:
        go(w, 'laptop', 'ssh cluster true'); L = []
        for wait in (1, 2, 4): time.sleep(wait); L.append((wait, w.run('laptop', 'ssh -O check cluster').code)); go(w, 'laptop', 'ssh cluster true')
        d['persist 3 s'] = L; end(w)
    save('config', d)
def tunnel():
    d = {}
    with world() as w:
        notebook(w); d['on cluster'] = both(w.run('cluster', 'curl -sS http://127.0.0.1:8888')); d['listens cluster'] = w.run('cluster', "ss -ltn 'sport = 8888'").out
        d['before'] = both(w.run('laptop', 'curl -sS http://127.0.0.1:8888')); d['no way'] = both(w.run('laptop', 'curl -sS -m 5 http://10.0.0.50:8888')); d['jump direct'] = both(w.run('jump', 'curl -sS -m 5 http://10.0.0.50:8888'))
        d['start'] = both(go(w, 'laptop', 'ssh -f -N -L 8888:127.0.0.1:8888 cluster')); d['listens laptop'] = w.run('laptop', "ss -ltnp 'sport = 8888'").out
        n = len(w.log('nb')); d['through'] = both(w.run('laptop', 'curl -sS http://127.0.0.1:8888')); d['notebook log'] = w.log('nb').splitlines()
        d['five'] = sorted(round(w.run('laptop', 'curl -sS http://127.0.0.1:8888').ms) for _ in range(5))
        caps = [w.capture('laptop', dev='lo', filt='tcp port 8888'), w.capture('laptop', filt='tcp port 22'), w.capture('cluster', dev='lo', filt='tcp port 8888')]; w.run('laptop', 'curl -sS http://127.0.0.1:8888'); d['captures'] = [[dict(short(r), sport=r.get('sport'), dport=r.get('dport')) for r in c.stop()] for c in caps]
        # curl's clock: when is the connection open, when is the answer there
        d['curl clock'] = w.run('laptop', "curl -s -o /dev/null -w '%{time_connect} %{time_starttransfer}' http://127.0.0.1:8888").out
        d['ssh log cluster'] = w.log('sshd_cluster').splitlines()[-6:]; end(w)
        notebook(w, where='10.0.0.50', text='the dashboard of the cluster machine', port=8890, name='dash'); d['third machine start'] = both(go(w, 'laptop', 'ssh -f -N -L 9000:10.0.0.50:8890 jump')); d['third machine'] = both(w.run('laptop', 'curl -sS http://127.0.0.1:9000')); d['dash log'] = w.log('dash').splitlines(); end(w)
        d['other port start'] = both(go(w, 'laptop', 'ssh -f -N -L 9000:127.0.0.1:8888 cluster')); d['other port'] = both(w.run('laptop', 'curl -sS http://127.0.0.1:9000')); end(w)
        go(w, 'laptop', 'ssh -f -N -L 8888:localhost:8888 cluster'); d['localhost'] = both(w.run('laptop', 'curl -sS http://localhost:8888')); end(w)
    save('tunnel', d)
def wrong():
    d = {}
    with world() as w:
        p = w.spawn('laptop', 'ssh -N -L 8888:127.0.0.1:8888 cluster', log='/tmp/t'); w.wait('laptop', 8888); d['nothing there'] = both(w.run('laptop', 'curl -sS http://127.0.0.1:8888')); time.sleep(.2); d['ssh says'] = open('/tmp/t').read().strip(); end(w); d['ask there, nothing'] = both(w.run('laptop', 'ssh cluster curl -sS http://127.0.0.1:8888'))
        notebook(w); p = w.spawn('laptop', 'ssh -N -L 8888:10.0.0.50:8888 cluster', log='/tmp/t'); w.wait('laptop', 8888); d['wrong address'] = both(w.run('laptop', 'curl -sS http://127.0.0.1:8888')); time.sleep(.2); d['wrong address, ssh'] = open('/tmp/t').read().strip(); end(w)
        p = w.spawn('laptop', 'ssh -N -L 8888:127.0.0.1:8888 jump', log='/tmp/t'); w.wait('laptop', 8888); d['wrong machine'] = both(w.run('laptop', 'curl -sS http://127.0.0.1:8888')); time.sleep(.2); d['wrong machine, ssh'] = open('/tmp/t').read().strip(); end(w)
        d['ask there, runs'] = both(w.run('laptop', 'ssh cluster curl -sS http://127.0.0.1:8888')); d['ask there, wrong address'] = both(w.run('laptop', 'ssh cluster curl -sS http://10.0.0.50:8888'))
        notebook(w, 'laptop', text="an old notebook on Ana's own laptop", name='old')
        d['taken'] = both(go(w, 'laptop', 'ssh -f -N -L 8888:127.0.0.1:8888 cluster')); d['taken, page'] = both(w.run('laptop', 'curl -sS http://127.0.0.1:8888')); d['taken, who'] = w.run('laptop', "ss -ltnp 'sport = 8888'").out; end(w)
        d['taken, strict'] = both(go(w, 'laptop', 'ssh -f -N -o ExitOnForwardFailure=yes -L 8888:127.0.0.1:8888 cluster')); d['taken, strict, who'] = w.run('laptop', "ss -ltnp 'sport = 8888'").out; end(w)
        d['taken, strict, 127.0.0.1'] = both(go(w, 'laptop', 'ssh -f -N -o ExitOnForwardFailure=yes -L 127.0.0.1:8888:127.0.0.1:8888 cluster')); d['v6 lo'] = w.run('laptop', 'cat /proc/net/if_inet6').out; end(w)
        d['stopped'] = both(w.run('laptop', 'curl -sS http://127.0.0.1:9000')); 
    save('wrong', d)
def shared():
    """who else reaches the notebook: ben on the same machine, somebody on another machine"""
    d = {}; sh('id ben >/dev/null 2>&1 || useradd -m -s /bin/bash ben'); q = lambda w, who, c, url, o='': both(w.run(c, as_user(who, f"curl -sS -m 5 {o} '{url}'")))
    with world() as w:
        notebook(w); L = '127.0.0.1:8888'; d['open'] = dict(ben=q(w, 'ben', 'cluster', 'http://' + L), other=q(w, 'ben', 'jump', 'http://10.0.0.50:8888')); d['log'] = w.log('nb').splitlines()
        notebook(w, where='0.0.0.0'); d['everywhere'] = dict(ben=q(w, 'ben', 'cluster', 'http://' + L), other=q(w, 'ben', 'jump', 'http://10.0.0.50:8888'))
        notebook(w, word='grey-cat-demo'); d['password'] = dict(ben=q(w, 'ben', 'cluster', 'http://' + L), other=q(w, 'ben', 'jump', 'http://10.0.0.50:8888'), ana=q(w, 'ana', 'cluster', f'http://{L}/?token=grey-cat-demo'), ps=w.run('cluster', as_user('ben', 'ps -eo user,args')).out.count('grey-cat-demo'))
        sh(f'rm -rf {A}/nb; install -d -o ana -g ana -m 700 {A}/nb'); notebook(w, where=f'{A}/nb/nb.sock', port='-'); d['socket'] = dict(ben=q(w, 'ben', 'cluster', 'http://localhost/', f'--unix-socket {A}/nb/nb.sock'), start=both(go(w, 'laptop', f'ssh -f -N -L 8888:{A}/nb/nb.sock cluster')), ana=both(w.run('laptop', 'curl -sS http://127.0.0.1:8888')), ls=w.run('cluster', f'ls -ld {A} {A}/nb {A}/nb/nb.sock').out); end(w)
    save('shared', d)
def others():
    """-R and -D"""
    d = {}
    with world() as w:
        notebook(w, 'laptop', text="the page on Ana's laptop", port=9000, name='mine'); d['R before'] = both(w.run('cluster', 'curl -sS http://127.0.0.1:7000')); d['R start'] = both(go(w, 'laptop', 'ssh -f -N -R 7000:127.0.0.1:9000 cluster')); time.sleep(.5); d['R'] = both(w.run('cluster', 'curl -sS http://127.0.0.1:7000')); d['R listens'] = w.run('cluster', "ss -ltn 'sport = 7000'").out; d['R other machine'] = both(w.run('jump', 'curl -sS -m 5 http://10.0.0.50:7000')); d['R all'] = both(go(w, 'laptop', 'ssh -f -N -R 0.0.0.0:7001:127.0.0.1:9000 cluster')); time.sleep(.5); d['R all listens'] = w.run('cluster', "ss -ltn 'sport = 7001'").out; end(w)
        notebook(w, where='10.0.0.50', port=8890, text='the dashboard of the cluster machine', name='dash'); notebook(w, 'jump', where='10.0.0.40', port=8891, text='the status page of the jump host', name='status'); notebook(w)
        d['D start'] = both(go(w, 'laptop', 'ssh -f -N -D 1080 jump')); P = 'curl -sS -m 5 --proxy socks5h://127.0.0.1:1080 '
        d['D one'] = both(w.run('laptop', P + 'http://10.0.0.50:8890')); d['D two'] = both(w.run('laptop', P + 'http://10.0.0.40:8891')); d['D loopback'] = both(w.run('laptop', P + 'http://127.0.0.1:8888')); d['dash log'] = w.log('dash').splitlines(); end(w)
    save('others', d)
ALL = dict(channel=channel, config=config, tunnel=tunnel, wrong=wrong, shared=shared, others=others)
if __name__ == '__main__':
    from measure2 import MORE; from measure3 import MORE3; ALL.update(MORE); ALL.update(MORE3)
    for n in sys.argv[1:] or ALL: ALL[n]()
