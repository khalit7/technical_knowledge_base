"""Lesson 21: a page that only the cluster machine can see (a notebook, here a small web server on its 127.0.0.1:8888) through a tunnel; one login for many channels; a copy that goes on; a session that survives."""
from netw import *
import ssh_world
if __name__ == '__main__':
    head(21, 'a tunnel, one login with many channels')
    with World('jump', 'cluster') as w:
        ssh_world.setup(w); os.makedirs('/tmp/nb', exist_ok=True); open('/tmp/nb/index.html', 'w').write('the notebook of the cluster machine\n'); w.spawn('cluster', [PY, '-m', 'http.server', '8888', '--bind', '127.0.0.1', '-d', '/tmp/nb'], log='/run/world/log/nb.log'); w.wait('cluster', 8888)
        w.show('laptop', 'curl -sS -m 3 http://127.0.0.1:8888/'); w.show('laptop', 'ssh -f -N -L 8888:127.0.0.1:8888 cluster >/dev/null 2>&1', label='ssh -f -N -L 8888:127.0.0.1:8888 cluster'); w.show('laptop', 'curl -sS -m 5 http://127.0.0.1:8888/')
        print('-- one login, many channels'); w.show('laptop', 'ssh -M -S /tmp/m -f -N jump >/dev/null 2>&1', label='ssh -M -S /tmp/m -f -N jump')
        for name, c in (('new login', 'ssh jump true'), ('one more channel', 'ssh -S /tmp/m jump true')):
            ms, tr = [], []
            for _ in range(5): o = w.run('laptop', c); ms.append(o.ms); tr.append(round(o.ms / TRIP, 1))
            print(f'  {name:<17} {sorted(ms)[2]:5.0f} ms, the time of {sorted(tr)[2]} trips (median of 5)')
        print('-- a large copy, cut in the middle, goes on'); w.delay(ONE_WAY, rate='100mbit'); sh('head -c 20000000 /dev/urandom > /tmp/model.bin; rm -f /home/ana/model.bin'); go = 'rsync --partial --append-verify --stats --timeout=5 /tmp/model.bin jump:model.bin'
        w.show('laptop', 'timeout -s INT 2.2 ' + go + " 2>&1 | tail -2", label=go + '     (stopped with Ctrl-C)'); time.sleep(.5); print('  on the jump host now:', w.run('jump', 'stat -c %s /home/ana/model.bin').out.strip(), 'of 20000000 bytes')
        w.show('laptop', go + " | grep -E 'Literal|Matched|total size|sent'"); print('  equal:', w.run('laptop', 'cmp /tmp/model.bin /home/ana/model.bin').code == 0); w.delay(ONE_WAY)
        print('-- a session that survives the connection'); w.show('laptop', "ssh jump \"tmux new-session -d -s train 'echo step 1; sleep 60'\""); w.show('laptop', 'ssh jump tmux ls')
