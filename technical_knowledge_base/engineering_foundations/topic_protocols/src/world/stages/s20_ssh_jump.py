"""Lesson 20: a login without a password crossing the line; its trips counted; then through the jump host to a machine that the laptop cannot reach."""
from netw import *
import ssh_world
if __name__ == '__main__':
    head(20, 'SSH, and a jump host')
    with World('jump', 'cluster') as w:
        ssh_world.setup(w, known=False); time.sleep(.2); w.show('laptop', 'cat ~/.ssh/config'); w.show('laptop', 'ssh -o BatchMode=yes jump hostname'); print('-- the first time: is this the right computer? The fingerprint, compared with the one the owner gave you')
        w.show('jump', 'ssh-keygen -lf /run/world/ssh/jump.pub'); w.show('laptop', 'ssh -o StrictHostKeyChecking=accept-new jump hostname')
        w.show('laptop', "ssh -v jump hostname 2>&1 | grep -E 'kex: algorithm|Server host key|matches the|Authentications that|Offering|accepts key|Authenticated to|^jump'", label='ssh -v jump hostname')
        cap = w.capture('laptop'); o = w.run('laptop', 'ssh jump hostname'); rows = cap.stop(); rows = rows[next(i for i, r in enumerate(rows) if r.get('flags') == ['SYN']):]; t0 = rows[0]['t']; done = max(r['t'] for r in rows if r['frm'] == 'jump' and r['data']) - t0
        print(f'one login and one command: from the first packet to the output {done:.0f} ms, the time of {done / TRIP:.1f} trips; {trips(rows)} trips one after the other, the closing included'); print_rows([dict(r, t=r['t'] - t0) for r in rows])
        print('\n-- the cluster machine cannot be reached'); w.show('laptop', 'ssh -o ConnectTimeout=3 -o ProxyJump=none cluster hostname'); w.show('laptop', 'ssh -o StrictHostKeyChecking=accept-new cluster hostname'); w.show('laptop', "ssh cluster 'echo $SSH_CONNECTION'")
        print('log of the cluster machine:'); print('\n'.join(l for l in w.log('sshd_cluster').splitlines() if 'Accepted' in l or 'Connection from' in l))
