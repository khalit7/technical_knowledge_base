"""Lesson 21: the tunnel stands, but nothing listens at its far end."""
from fail import *
import ssh_world
head(21, 'a tunnel to a closed port')
with World('jump', 'cluster') as w: ssh_world.setup(w); w.show('laptop', 'ssh -N -L 8888:127.0.0.1:8888 cluster >/tmp/t 2>&1 &', label='ssh -N -L 8888:127.0.0.1:8888 cluster &'); w.wait('laptop', 8888); w.show('laptop', 'curl -sS -m 5 http://127.0.0.1:8888/'); print('the ssh command says:', open('/tmp/t').read())
