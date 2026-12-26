"""Every run of lesson 20, inside the course's sealed container (run.sh). Each function writes out/<name>.json. Nothing leaves the container; every key and password is made there and thrown away with it.
Ana's laptop works as root with /root/.ssh (the page writes ~/.ssh). The jump host and the cluster machine share the home folder /home/ana, as the machines of a cluster often do."""
import base64, json, os, pty, re, select, shutil, statistics as st, subprocess, sys, time
sys.path[:0] = ['/mine']
import netw
netw.COMPUTERS['stranger'] = [('service', '203.0.113.66'), ('inside', '10.0.0.66')]; netw.WHO.update({'203.0.113.66': 'stranger', '10.0.0.66': 'stranger'})
from netw import *
import ssh_world
HOME, A, M = '/root/.ssh', '/home/ana', '/run/world/ssh20'; PW = 'blue-sky-demo'
def save(name, d): json.dump(d, open(f'/out/{name}.json', 'w'), indent=1); print(f'-- {name}'); print(json.dumps(d, indent=1)[:14000])
def put(f, t, mode=0o600, own=None): os.makedirs(os.path.dirname(f), exist_ok=True); open(f, 'w').write(t); os.chmod(f, mode); own and shutil.chown(f, own, own)
def host_key(c, new=False): os.makedirs(M, exist_ok=True); new and sh(f'rm -f {M}/{c} {M}/{c}.pub'); sh(f'test -f {M}/{c} || ssh-keygen -q -t ed25519 -N "" -C {c} -f {M}/{c}'); return open(f'{M}/{c}.pub').read()
def finger(c): return sh(f'ssh-keygen -lf {M}/{c}.pub').split()[1]
def sshd(w, c, key, port=22, name=None, **o):
    """the real sshd on computer c with host key `key`; o changes settings"""
    name = name or c; host_key(key); os.makedirs('/run/sshd', exist_ok=True)
    s = dict(Port=port, HostKey=f'{M}/{key}', PasswordAuthentication='no', KbdInteractiveAuthentication='no', PermitRootLogin='no', UsePAM='no', PrintMotd='no', PrintLastLog='no', PerSourcePenalties='no', LogLevel='VERBOSE', Subsystem='sftp internal-sftp', PidFile='none'); s.update(o)
    put(f'{M}/{name}.conf', ''.join(f'{k} {v}\n' for k, v in s.items())); n = 'sshd_' + name
    if n in w.procs: w.stop(n)
    w.procs[n] = p = w.spawn(c, ['/usr/sbin/sshd', '-D', '-e', '-f', f'{M}/{name}.conf'], log=f'{RUN}/log/{n}.log'); w.wait(c, port, None, p, n)
def log(w, name): time.sleep(.25); return [l for l in w.log('sshd_' + name).splitlines() if not l.startswith('Server listening')]
def own_key():
    """Ana's pair, the same in every run of one container (keygen makes it, with a passphrase; here the copy without one)"""
    sh(f'test -f /tmp/ana || ssh-keygen -q -t ed25519 -N "" -C ana@laptop -f /tmp/ana; cp /tmp/ana {HOME}/id_ed25519; cp /tmp/ana.pub {HOME}/id_ed25519.pub; chmod 600 {HOME}/id_ed25519')
def allow(*pubs): put(f'{A}/.ssh/authorized_keys', ''.join(pubs), 0o600, 'ana'); os.chmod(A + '/.ssh', 0o700); shutil.chown(A + '/.ssh', 'ana', 'ana')
pub = lambda: open(f'{HOME}/id_ed25519.pub').read()
def known(**k): put(f'{HOME}/known_hosts', ''.join(f'{n} {" ".join(host_key(c).split()[:2])}\n' for n, c in (('jump.test', 'jump'), ('10.0.0.50', 'cluster')) if k.get(c, True)), 0o600)
def world(*more, **k):
    """laptop, jump host, cluster machine; Ana's public half is on both, both host keys are known"""
    w = World('jump', 'cluster', *more, **k); sh(f"usermod -p '*' ana; rm -rf {A}/.ssh {HOME} /tmp/ssh-*; mkdir -p {A}/.ssh; mkdir -m 700 -p {HOME}; chmod 700 {A}"); own_key(); allow(pub()); known()
    put(f'{HOME}/config', ssh_world.CONFIG); sshd(w, 'jump', 'jump'); sshd(w, 'cluster', 'cluster'); w.run('laptop', 'dig jump.test'); return w
def false_jump(w, **o):
    """somebody on the middle router answers for jump.test: port 22 of its address leads to an sshd of his own, which takes every key"""
    put(f'{M}/any.sh', '#!/bin/sh\necho "$1 $2"\n', 0o755); sshd(w, 'middle', 'false', 2222, 'false', AuthorizedKeysCommand=f'{M}/any.sh %t %k', AuthorizedKeysCommandUser='nobody', **o)
    w._in('middle', '''nft -f - <<'X'
table ip lure {
  chain in { type nat hook prerouting priority dstnat; ip daddr 203.0.113.40 tcp dport 22 redirect to :2222; }
}
X''')
def typed(w, c, command, answers=(), timeout=25):
    """a command in a real terminal; answers: (what must appear, what is typed)"""
    pid, fd = pty.fork()
    if not pid: os.environ.update(w.env()); os.environ.update(TERM='dumb', HOME='/root'); os.execvp('nsenter', w.cmd(c, command))
    b, a, t = '', list(answers), time.time()
    while time.time() - t < timeout:
        r, _, _ = select.select([fd], [], [], .2)
        if r:
            try: d = os.read(fd, 4096)
            except OSError: break
            if not d: break
            b += d.decode(errors='replace')
        if a and re.search(a[0][0], b): q = a.pop(0); time.sleep(.15); os.write(fd, (q[1] + '\n').encode())
    try: _, s = os.waitpid(pid, os.WNOHANG if time.time() - t >= timeout else 0)
    except ChildProcessError: s = 0
    return dict(out=b.replace('\r\n', '\n').replace('\r', '\n').strip(), code=os.waitstatus_to_exitcode(s))
def both(o): return dict(out=o.out.rstrip(), err=o.err.rstrip(), code=o.code, ms=round(o.ms))
short = lambda r: dict(t=r['t'], frm=r['frm'], to=r['to'], data=r['data'], bytes=r['bytes'], what=r['what'])


def old():
    """before SSH: name and password on the line, read on the middle router"""
    with world() as w:
        w.procs['old'] = w.spawn('jump', [PY, '/mine/old_login.py'], log='/tmp/old.log'); w.wait('jump', 2323)
        cap = w.capture('middle', dev='service', filt='tcp port 2323'); o = typed(w, 'laptop', 'nc jump.test 2323', [('name: ', 'ana'), ('password: ', PW)]); rows = cap.stop()
        save('old', dict(seen=o, rows=[dict(short(r), text=r['payload'].decode()) for r in rows if r['data']]))
def whole():
    with world() as w:
        o = w.run('laptop', 'ssh jump hostname'); v = w.run('laptop', 'ssh -v jump hostname'); cap = w.capture('middle', dev='service', filt='tcp port 22'); w.run('laptop', 'ssh jump hostname'); rows = cap.stop()
        save('whole', dict(plain=both(o), v=v.err.splitlines(), key_bytes=len(base64.b64decode(pub().split()[1])), pub=pub(), rows=[short(r) for r in rows], readable=[r['what'] for r in rows if r['what'].startswith('SSH-')], secret_lines=len(open(HOME + '/id_ed25519').read().split('\n')) - 1, log=log(w, 'jump'), seen={t: any(t.encode() in r['payload'] for r in rows if r.get('data')) for t in ('ana', 'hostname', 'OpenSSH_10.0p2', 'mlkem768x25519-sha256')}))
def first():
    """the first question, and three answers; then what stands in known_hosts"""
    d = {}
    with world() as w:
        good = finger('jump'); host_key('false'); d['owner'] = w.run('jump', f'ssh-keygen -lf {M}/jump.pub').out.strip(); d['good'], d['false'] = good, finger('false')
        for n, a in (('good', [('fingerprint\\]\\)', good)]), ('no', [('fingerprint\\]\\)', 'no')])):
            known(jump=False); d['answer ' + n] = typed(w, 'laptop', 'ssh jump hostname', a)
            if n == 'good': d['known'] = open(HOME + '/known_hosts').read().splitlines(); d['find'] = both(w.run('laptop', 'ssh-keygen -F jump.test')); d['again'] = both(w.run('laptop', 'ssh jump hostname'))
        known(jump=False); d['script'] = both(w.run('laptop', 'ssh jump hostname'))
        false_jump(w); known(jump=False); d['false machine, owner\'s fingerprint pasted'] = typed(w, 'laptop', 'ssh jump hostname', [('fingerprint\\]\\)', good), ("'no' or the fingerprint", 'no')])
        known(jump=False); d['false machine, yes'] = typed(w, 'laptop', 'ssh jump hostname', [('fingerprint\\]\\)', 'yes')]); d['false log'] = log(w, 'false')
    save('first', d)
def changed():
    """the jump host is set up again and has a new host key; the way out; then somebody else answers"""
    d = {}
    with world() as w:
        w.stop('sshd_jump'); d['old key'] = finger('jump'); host_key('jump', new=True); sshd(w, 'jump', 'jump'); d['new key'] = finger('jump'); d['rebuilt'] = both(w.run('laptop', 'ssh jump hostname'))
        d['remove'] = both(w.run('laptop', 'ssh-keygen -R jump.test')); d['then'] = typed(w, 'laptop', 'ssh jump hostname', [('fingerprint\\]\\)', finger('jump'))]); d['after'] = both(w.run('laptop', 'ssh jump hostname'))
        false_jump(w); d['false'] = both(w.run('laptop', 'ssh jump hostname')); d['false key'] = finger('false'); d['switched off'] = both(w.run('laptop', 'ssh -o StrictHostKeyChecking=no -o UserKnownHostsFile=/dev/null jump hostname')); d['off log'] = log(w, 'false')
    save('changed', d)


def parts(b):
    """the text that is signed for a login (RFC 4252, section 7, and OpenSSH's PROTOCOL, publickey-hostbound-v00)"""
    from tap_agent_tools import take
    sid, r = take(b); assert r[0] == 50; user, r = take(r[1:]); service, r = take(r); method, r = take(r); assert r[0] == 1; alg, r = take(r[1:]); blob, r = take(r); host = take(r)[0] if r else b''
    return dict(session=sid.hex(), user=user.decode(), service=service.decode(), method=method.decode(), alg=alg.decode(), blob=base64.b64encode(blob).decode(), host=base64.b64encode(host).decode(), bytes=len(b))
def check(blob, sig, data):
    from tap_agent_tools import take
    from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey as K
    from cryptography.exceptions import InvalidSignature
    try: K.from_public_bytes(take(take(blob)[1])[0]).verify(take(take(sig)[1])[0], data); return True
    except InvalidSignature: return False
def replay():
    """Ana logs in at a false machine that takes every key. What it has then: her public half and one signature. It tries both at the genuine jump host."""
    d = {}
    with world('stranger') as w:
        sh(f'eval $(ssh-agent -a /tmp/real.sock) >/dev/null; SSH_AUTH_SOCK=/tmp/real.sock ssh-add -q {HOME}/id_ed25519'); tape = '/tmp/tape.txt'
        w.procs['tap'] = w.spawn('laptop', [PY, '/mine/tap_agent.py', 'tap', '/tmp/tap.sock', '/tmp/real.sock', tape], log='/tmp/tap.log'); time.sleep(.6)
        false_jump(w); known(jump=False); d['at the false machine'] = typed(w, 'laptop', 'SSH_AUTH_SOCK=/tmp/tap.sock ssh jump hostname', [('fingerprint\\]\\)', 'yes')]); d['false log'] = log(w, 'false')
        w._in('middle', 'nft delete table ip lure'); known(); d['genuine'] = both(w.run('laptop', 'SSH_AUTH_SOCK=/tmp/tap.sock ssh jump hostname')); T = [{k: base64.b64decode(v) for k, v in json.loads(l).items()} for l in open(tape)]; assert len(T) == 2
        d['signed'] = [parts(t['data']) for t in T]; d['sig bytes'] = [len(t['sig']) for t in T]; d['host keys'] = {c: host_key(c).split()[1] for c in ('false', 'jump')}
        d['fits'] = [[check(T[s]['blob'], T[s]['sig'], T[t]['data']) for t in (0, 1)] for s in (0, 1)]
        # the stranger's own ssh, with the public half and an agent that always gives the old signature
        put('/tmp/s/ana.pub', pub(), 0o600); w.procs['rep'] = w.spawn('stranger', [PY, '/mine/tap_agent.py', 'replay', '/tmp/rep.sock', tape], log='/tmp/rep.log'); time.sleep(.6); n = len(log(w, 'jump'))
        base = "ssh -F none -o StrictHostKeyChecking=accept-new -o UserKnownHostsFile=/tmp/s/known -o IdentitiesOnly=yes -i /tmp/s/ana.pub "
        d['old signature'] = both(w.run('stranger', 'SSH_AUTH_SOCK=/tmp/rep.sock ' + base + '-v ana@203.0.113.40 hostname')); d['jump log'] = log(w, 'jump')[n:]; n = len(log(w, 'jump'))
        d['public half only'] = both(w.run('stranger', 'SSH_AUTH_SOCK= ' + base + '-v ana@203.0.113.40 hostname')); d['jump log 2'] = log(w, 'jump')[n:]
        put('/tmp/s/copy', open(A + '/.ssh/authorized_keys').read(), 0o600); d['copied file as key'] = both(w.run('stranger', 'SSH_AUTH_SOCK= ssh -F none -o UserKnownHostsFile=/tmp/s/known -o IdentitiesOnly=yes -i /tmp/s/copy ana@203.0.113.40 hostname')); d['the copy'] = open('/tmp/s/copy').read(); sh('pkill ssh-agent; true')
    save('replay', d)
def password():
    """the same false machine, but Ana logs in with a password: it has to be given the password itself, to look whether it is right"""
    d = {}
    with world('stranger') as w:
        h = sh(f'openssl passwd -6 {PW}').strip(); sh(['usermod', '-p', h, 'ana']); put('/tmp/note.sh', '#!/bin/sh\nread -r p; echo "$PAM_USER $p" >> /tmp/notes.txt\n', 0o755); put('/etc/pam.d/false20', 'auth required pam_exec.so expose_authtok quiet /tmp/note.sh\naccount required pam_permit.so\nsession required pam_permit.so\n', 0o644)
        ask = '-o PubkeyAuthentication=no '; sshd(w, 'jump', 'jump', PasswordAuthentication='yes')
        false_jump(w, UsePAM='yes', PAMServiceName='false20', PasswordAuthentication='yes'); known(jump=False); cap = w.capture('router', dev='home', filt='tcp port 22')
        d['at the false machine'] = typed(w, 'laptop', f'ssh {ask}jump hostname', [('fingerprint\\]\\)', 'yes'), ('password: ', PW)]); d['on the line'] = any(PW.encode() in r['payload'] for r in cap.stop() if r.get('data')); d['notes'] = open('/tmp/notes.txt').read().strip() if os.path.exists('/tmp/notes.txt') else ''; d['false log'] = log(w, 'false')
        d['stranger'] = typed(w, 'stranger', f'ssh -F none -o UserKnownHostsFile=/tmp/k2 -o StrictHostKeyChecking=accept-new {ask}ana@203.0.113.40 "hostname; whoami"', [('password: ', d['notes'].split(' ')[-1])])
    save('password', d)


def keygen():
    """make a key, bring the public half to the machine, use it; then the rights"""
    d = {}
    with world() as w:
        h = sh(f'openssl passwd -6 {PW}').strip(); sh(['usermod', '-p', h, 'ana']); sshd(w, 'jump', 'jump', PasswordAuthentication='yes'); sh(f'rm -f {HOME}/id_ed25519* {A}/.ssh/authorized_keys'); d['before'] = typed(w, 'laptop', 'ssh jump hostname', [('password: ', 'wrong')], 5)['out']
        d['keygen'] = typed(w, 'laptop', 'ssh-keygen -t ed25519 -C ana@laptop', [('save the key.*: ', ''), ('Enter passphrase.*: ', 'three-old-boats'), ('same passphrase again: ', 'three-old-boats')])
        d['ls'] = w.run('laptop', f'ls -l {HOME}').out; d['pub'] = pub(); d['copy'] = typed(w, 'laptop', 'ssh-copy-id jump', [('password: ', PW)]); d['authorized'] = open(A + '/.ssh/authorized_keys').read(); d['same'] = d['authorized'] == d['pub']
        d['login'] = typed(w, 'laptop', 'ssh jump hostname', [('passphrase for key.*: ', 'three-old-boats')]); d['wrong passphrase'] = typed(w, 'laptop', 'ssh -o NumberOfPasswordPrompts=1 -o PasswordAuthentication=no jump hostname', [('passphrase for key.*: ', 'four-old-boats')])
        # the agent
        d['agent'] = typed(w, 'laptop', 'eval "$(ssh-agent)"; ssh-add; ssh-add -l; ssh jump hostname; ssh jump hostname; ssh-agent -k >/dev/null', [('passphrase for.*: ', 'three-old-boats')])
        d['ms per try'] = [round(w.run('laptop', f'ssh-keygen -y -P x -f {HOME}/id_ed25519').ms) for _ in range(5)]
        sh(f'cp {HOME}/id_ed25519 /tmp/ana; cp {HOME}/id_ed25519.pub /tmp/ana.pub; ssh-keygen -q -p -P three-old-boats -N "" -f /tmp/ana')
    with world() as w:
        os.chmod(HOME + '/id_ed25519', 0o644); d['secret readable'] = both(w.run('laptop', 'ssh jump hostname')); os.chmod(HOME + '/id_ed25519', 0o600); os.chmod(A + '/.ssh/authorized_keys', 0o666); n = len(log(w, 'jump')); d['list writable'] = both(w.run('laptop', 'ssh jump hostname')); d['list writable log'] = log(w, 'jump')[n:]
        os.chmod(A + '/.ssh/authorized_keys', 0o600); d['mended'] = both(w.run('laptop', 'ssh jump hostname')); d['rights'] = w.run('jump', f'ls -ld {A} {A}/.ssh {A}/.ssh/authorized_keys').out
    save('keygen', d)
def denied():
    """four causes, one sentence at the client; the server's log tells them apart"""
    d = {}
    with world() as w:
        def go(name, cmd='ssh jump hostname', **k):
            n = len(log(w, 'jump')); o = both(w.run('laptop', cmd)); v = w.run('laptop', cmd.replace('ssh ', 'ssh -v ', 1)).err.splitlines(); L = log(w, 'jump')[n:]; d[name] = dict(client=o, v=[l for l in v if re.search('Authentications that can|Offering|accepts key|identity file|No more|Trying private|Authenticated', l)], log=L[:len(L) // 2], cmd=cmd)
        go('fine'); allow(); go('public half missing'); allow(pub())
        sh(f'ssh-keygen -q -t ed25519 -N "" -C work -f {HOME}/id_work'); put(f'{HOME}/config', ssh_world.CONFIG.replace('id_ed25519', 'id_work')); go('config names another key'); put(f'{HOME}/config', ssh_world.CONFIG.replace('id_ed25519', 'id_ed25591')); go('config names a missing file'); put(f'{HOME}/config', ssh_world.CONFIG)
        os.chmod(A + '/.ssh/authorized_keys', 0o666); go('list writable'); os.chmod(A + '/.ssh/authorized_keys', 0o600)
        # many keys in the agent
        sh('eval $(ssh-agent -a /tmp/many.sock) >/dev/null'); 
        for i in range(7): sh(f'ssh-keygen -q -t ed25519 -N "" -C other{i + 1} -f /tmp/other{i + 1}; SSH_AUTH_SOCK=/tmp/many.sock ssh-add -q /tmp/other{i + 1}')
        put(f'{HOME}/config', ssh_world.CONFIG.replace('  IdentitiesOnly yes\n', '')); go('seven other keys, without IdentitiesOnly', 'SSH_AUTH_SOCK=/tmp/many.sock ssh jump hostname'); put(f'{HOME}/config', ssh_world.CONFIG); go('seven other keys, with IdentitiesOnly', 'SSH_AUTH_SOCK=/tmp/many.sock ssh jump hostname'); sh('pkill ssh-agent; true')
        d['refused'] = both(w.run('laptop', 'ssh -p 2200 jump hostname')); w.silent('203.0.113.40', 22); d['silent'] = both(w.run('laptop', 'ssh -o ConnectTimeout=5 jump hostname'))
    save('denied', d)


def reason():
    """more of section 8: a mistyped user; the same refusals in the log at sshd's default setting (LogLevel INFO); two more causes on the machine"""
    d = {}
    with world() as w:
        def go(name, cmd='ssh jump hostname'):
            n = len(log(w, 'jump')); o = both(w.run('laptop', cmd)); v = w.run('laptop', cmd.replace('ssh ', 'ssh -v ', 1)).err.splitlines(); L = log(w, 'jump')[n:]; d[name] = dict(client=o, v=[l for l in v if re.search('Offering|accepts key', l)], log=L[:len(L) // 2], cmd=cmd)
        go('wrong user', 'ssh anna@jump hostname')
        os.chmod(A, 0o777); go('home writable'); os.chmod(A, 0o700)
        sshd(w, 'jump', 'jump', AllowUsers='ben'); go('AllowUsers')
        sh(f'ssh-keygen -q -t ed25519 -N "" -C work -f {HOME}/id_work; true')
        sshd(w, 'jump', 'jump', LogLevel='INFO'); go('INFO fine'); go('INFO wrong user', 'ssh anna@jump hostname')
        allow(); go('INFO public half missing'); allow(pub())
        put(f'{HOME}/config', ssh_world.CONFIG.replace('id_ed25519', 'id_work')); go('INFO config names another key'); put(f'{HOME}/config', ssh_world.CONFIG)
        os.chmod(A + '/.ssh/authorized_keys', 0o666); go('INFO list writable'); os.chmod(A + '/.ssh/authorized_keys', 0o600)
    save('reason', d)


def jump():
    """to the cluster machine: directly, through the jump host, and with a forwarded agent; and what the administrator of the jump host can do each time"""
    d = {}
    with world() as w:
        d['direct'] = both(w.run('laptop', 'ssh -o ProxyJump=none -o ConnectTimeout=3 cluster hostname')); d['through'] = both(w.run('laptop', 'ssh cluster hostname')); d['same by hand'] = both(w.run('laptop', 'ssh -J jump.test 10.0.0.50 hostname')); d['from'] = w.run('laptop', "ssh cluster 'echo $SSH_CONNECTION'").out.strip()
        n = len(log(w, 'jump')); m = len(log(w, 'cluster')); cap = w.capture('jump', dev='inside', filt='tcp port 22'); w.run('laptop', "ssh cluster 'echo secret-of-ana'"); rows = cap.stop(); d['jump log'], d['cluster log'] = log(w, 'jump')[n:], log(w, 'cluster')[m:]
        d['relayed'] = dict(up=sum(r['data'] for r in rows if r['to'] == 'cluster'), down=sum(r['data'] for r in rows if r['frm'] == 'cluster'), readable=[r['what'] for r in rows if r['what'].startswith('SSH-')], secret_seen=any(b'secret-of-ana' in r['payload'] for r in rows if r.get('data')))
        # the administrator of the jump host while Ana is logged in on the cluster machine
        look = "ls /tmp/ssh-*/agent.* 2>/dev/null"; use = "for s in $(ls /tmp/ssh-*/agent.* 2>/dev/null); do SSH_AUTH_SOCK=$s ssh -F none -o StrictHostKeyChecking=accept-new -o UserKnownHostsFile=/tmp/k3 ana@10.0.0.50 'hostname; whoami'; done"
        sh(f'eval $(ssh-agent -a /tmp/ana.sock) >/dev/null; SSH_AUTH_SOCK=/tmp/ana.sock ssh-add -q {HOME}/id_ed25519')
        for name, cmd in (('ProxyJump', 'SSH_AUTH_SOCK=/tmp/ana.sock ssh cluster "sleep 6"'), ('ssh -A', 'SSH_AUTH_SOCK=/tmp/ana.sock ssh -A jump "ssh -o StrictHostKeyChecking=accept-new 10.0.0.50 hostname; sleep 6"')):
            p = w.spawn('laptop', cmd); time.sleep(3.5); d['admin, ' + name] = dict(cmd=cmd.split(' ', 1)[1], look=both(w.run('jump', look)), list=both(w.run('jump', "for s in $(ls /tmp/ssh-*/agent.* 2>/dev/null); do SSH_AUTH_SOCK=$s ssh-add -l; done")), use=both(w.run('jump', use))); d['admin, ' + name]['ana'] = p.communicate()[0]
        d['copy from jump afterwards'] = both(w.run('jump', look)); sh('pkill ssh-agent; true')
        # a false machine behind the jump host: the laptop checks the cluster machine's host key itself
        host_key('other'); sshd(w, 'cluster', 'other', name='cluster'); d['false cluster'] = both(w.run('laptop', 'ssh cluster hostname'))
    save('jump', d)
NODELAY = '''import socket,sys,os,select
s=socket.create_connection(("jump.test",22)); s.setsockopt(6,1,1)
while True:
    r,_,_=select.select([0,s],[],[])
    if 0 in r:
        b=os.read(0,65536)
        if not b: break
        s.sendall(b)
    if s in r:
        b=s.recv(65536)
        if not b: break
        os.write(1,b)
'''
def count():
    d = {}
    with world() as w:
        R = []
        for i in range(5):
            w.run('laptop', 'ip tcp_metrics flush all'); cap = w.capture('laptop', filt='tcp port 22'); o = w.run('laptop', 'ssh jump hostname'); rows = cap.stop(); done = [r['t'] for r in rows if r['frm'] == 'jump' and r['data']][-1]; R.append(dict(ms=round(o.ms), out=done, trips=trips(rows), rows=[short(r) for r in rows]))
        d['runs'] = R; d['median'] = st.median(r['ms'] for r in R); d['median out'] = st.median(r['out'] for r in R)
        # the messages by name, with the time at which ssh writes about them
        for k in range(1):
            cap = w.capture('laptop', filt='tcp port 22'); t0 = time.time(); p = w.spawn('laptop', 'ssh -vvv jump hostname'); L = []
            while (l := p.stderr.readline()): L.append((round((time.time() - t0) * 1000, 1), l.rstrip()))
            p.wait(); rows = cap.stop(); d['vvv'] = [x for x in L if re.search(r'packet: type|Connecting to|Connection established|version string|Authentications that|Offering|accepts key|Authenticated to|session id|Sending command|SSH2_MSG', x[1])]; d['vvv rows'] = [short(r) for r in rows]
        put('/tmp/nd.py', NODELAY); f = [round(w.run('laptop', f"ssh -o ProxyCommand='{PY} -S -E /tmp/nd.py' jump hostname").ms) for _ in range(5)]; g = [round(w.run('laptop', "ssh -o ProxyCommand='nc jump.test 22' jump hostname").ms) for _ in range(5)]; d['nodelay'] = dict(runs=f, median=st.median(f), nc=g, nc_median=st.median(g))
        cap = w.capture('laptop', filt='tcp port 22'); w.run('laptop', f"ssh -o ProxyCommand='{PY} -S -E /tmp/nd.py' jump hostname"); d['nodelay']['rows'] = [short(r) for r in cap.stop()]
        g = [round(w.run('laptop', 'ssh cluster hostname').ms) for _ in range(5)]; d['through'] = dict(runs=g, median=st.median(g)); cap = w.capture('laptop', filt='tcp port 22'); w.run('laptop', 'ssh cluster hostname'); d['through']['rows'] = [short(r) for r in cap.stop()]
    save('count', d)
def config():
    d = {}
    with world() as w:
        d['file'] = open(HOME + '/config').read(); d['G cluster'] = [l for l in w.run('laptop', 'ssh -G cluster').out.splitlines() if re.match('(user|hostname|port|identityfile|identitiesonly|proxyjump|forwardagent|stricthostkeychecking) ', l)]; d['G jump'] = [l for l in w.run('laptop', 'ssh -G jump').out.splitlines() if re.match('(user|hostname|port|identityfile|identitiesonly|proxyjump|forwardagent) ', l)]
        d['long'] = both(w.run('laptop', 'ssh -F none -i ~/.ssh/id_ed25519 -o IdentitiesOnly=yes ana@jump.test hostname')); d['no user'] = both(w.run('laptop', 'ssh -F none jump.test hostname')); d['V'] = w.run('laptop', 'ssh -V').err.strip()
        put(f'{HOME}/config', 'Host *\n  User ben\n' + ssh_world.CONFIG); d['first wins'] = [l for l in w.run('laptop', 'ssh -G jump').out.splitlines() if l.startswith('user ')]
    save('config', d)
def box():
    """who can log in? what the stranger holds x which machine answers x is the agent passed on. His goal: into the cluster machine as Ana, from his own computer in the same network."""
    d = {}; PASS = 'three-old-boats'
    with world('stranger') as w:
        sh(f'cp {HOME}/id_ed25519 /tmp/locked; ssh-keygen -q -p -P "" -N {PASS} -f /tmp/locked; cp {HOME}/id_ed25519 /tmp/open')
        sh(f'eval $(ssh-agent -a /tmp/ana.sock) >/dev/null; SSH_AUTH_SOCK=/tmp/ana.sock ssh-add -q {HOME}/id_ed25519'); put('/tmp/s/ana.pub', pub(), 0o644); put('/tmp/pw.sh', '#!/bin/sh\necho 123456\n', 0o755)
        O = "ssh -F none -o StrictHostKeyChecking=accept-new -o UserKnownHostsFile=/tmp/k4 -o ConnectTimeout=5 -o IdentitiesOnly=yes "; hold = {'nothing': '-o IdentityFile=none', 'public': '-i /tmp/s/ana.pub', 'locked': '-i /tmp/locked', 'open': '-i /tmp/open'}
        for m in ('genuine', 'broken', 'false-known', 'false-first'):
            if m == 'false-known': false_jump(w)
            for a in ('off', 'on'):
                known(jump=m != 'false-first'); first = '-o StrictHostKeyChecking=accept-new ' if m == 'false-first' else ''; p = w.spawn('laptop', f'SSH_AUTH_SOCK=/tmp/ana.sock ssh {first}{"-A " if a == "on" else ""}jump "hostname; sleep 9"'); time.sleep(2)
                socks = sh('ls /tmp/ssh-*/agent.* 2>/dev/null; true').split() if m != 'genuine' else []
                for h, opt in hold.items():
                    o = w.run('stranger', f'SSH_AUTH_SOCK= SSH_ASKPASS=/tmp/pw.sh SSH_ASKPASS_REQUIRE=force {O}{opt} ana@10.0.0.50 "hostname; whoami"'); got = o.out.split(); by = 'file' if got == ['cluster', 'ana'] else ''; e = o.err.strip().splitlines()
                    s = w.run('stranger', f'SSH_AUTH_SOCK={socks[0]} ssh -F none -o StrictHostKeyChecking=accept-new -o UserKnownHostsFile=/tmp/k4 ana@10.0.0.50 "hostname; whoami"').out.split() if socks else []
                    d[f'{h} {m} {a}'] = dict(file=got, agent=s, err=e[-1:] )
                so, se = p.communicate(); t = (so + se).strip().splitlines()
                for h in hold: d[f'{h} {m} {a}']['ana'] = [so.strip(), next((l for l in t if 'verification failed' in l), '')]
        sh('pkill ssh-agent; true')
    save('box', d)
def copied():
    """the opening: the stranger tries to log in with a copy of Ana's public half; and what a listener finds of six things, on a login of Ana's"""
    with world('stranger') as w:
        put('/tmp/s/copy', open(A + '/.ssh/authorized_keys').read(), 0o600); o = both(w.run('stranger', 'unset SSH_AUTH_SOCK; cd /tmp/s; ssh -F none -i copy ana@jump.test hostname'))        # -F none: all computers of the world share one home folder, and the stranger must not read Ana's config
        cap = w.capture('middle', dev='service', filt='tcp port 22'); fine = both(w.run('laptop', 'ssh jump hostname')); P = b''.join(r['payload'] for r in cap.stop() if r.get('data')); key = lambda s: base64.b64decode(s.split()[1])
        find = {'version': b'OpenSSH_10.0p2', 'method': b'mlkem768x25519-sha256', 'host key': key(host_key('jump')), 'user': b'ana', 'command': b'hostname', "Ana's public half": key(pub())}
    save('copied', dict(stranger=o, fine=fine, readable={k: v in P for k, v in find.items()}))
RUNS = dict(keygen=keygen, old=old, whole=whole, first=first, replay=replay, password=password, denied=denied, reason=reason, jump=jump, count=count, config=config, box=box, copied=copied, changed=changed)      # in this order: keygen makes the pair that all others use, changed gives the jump host a new key
if __name__ == '__main__':
    for n in sys.argv[1:] or RUNS: RUNS[n]()
