"""Everything SSH needs, made new in each container: host keys for the jump host and the cluster machine, Ana's key pair on the laptop, and the settings of both sides. Password login is off."""
import os
D = '/run/world/ssh'
CONFIG = '''Host jump
  HostName jump.test
Host cluster
  HostName 10.0.0.50
  ProxyJump jump
Host *
  User ana
  IdentityFile ~/.ssh/id_ed25519
  IdentitiesOnly yes
'''
def setup(w, known=True):
    from netw import sh
    os.makedirs(D, exist_ok=True); os.makedirs('/root/.ssh', mode=0o700, exist_ok=True); os.makedirs('/run/sshd', exist_ok=True)
    sh("usermod -p '*' ana"); sh('test -f /root/.ssh/id_ed25519 || ssh-keygen -q -t ed25519 -N "" -C ana@laptop -f /root/.ssh/id_ed25519'); sh(f'cp /root/.ssh/id_ed25519.pub {D}/authorized; chmod 755 {D}; chmod 644 {D}/authorized')
    open('/root/.ssh/config', 'w').write(CONFIG); lines = ''
    for c, names in (('jump', 'jump.test'), ('cluster', '10.0.0.50')):
        if c not in w.pid: continue
        host_key(c); lines += names + ' ' + ' '.join(open(f'{D}/{c}.pub').read().split()[:2]) + '\n'
        open(f'{D}/{c}.conf', 'w').write(f'''Port 22
HostKey {D}/{c}
AuthorizedKeysFile {D}/authorized
PasswordAuthentication no
KbdInteractiveAuthentication no
PermitRootLogin no
UsePAM no
PrintMotd no
PrintLastLog no
PerSourcePenalties no
LogLevel VERBOSE
Subsystem sftp internal-sftp
PidFile none
''')
        w.procs['sshd_' + c] = p = w.spawn(c, ['/usr/sbin/sshd', '-D', '-e', '-f', f'{D}/{c}.conf'], log=f'/run/world/log/sshd_{c}.log'); w.wait(c, 22, None, p, 'sshd_' + c)
    open('/root/.ssh/known_hosts', 'w').write(lines if known else '')
def host_key(c, new=False):
    from netw import sh
    if new: sh(f'rm -f {D}/{c} {D}/{c}.pub')
    sh(f'test -f {D}/{c} || ssh-keygen -q -t ed25519 -N "" -C {c} -f {D}/{c}')
