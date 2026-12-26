"""Lesson 20: the server does not know the key, and does not say more; its own log does."""
from fail import *
import ssh_world
head(20, 'permission denied')
with World('jump') as w: ssh_world.setup(w); open('/run/world/ssh/authorized', 'w').write(''); w.show('laptop', 'ssh jump hostname'); w.show('laptop', 'ssh ben@jump hostname'); time.sleep(.2); print('log of the jump host:'); print('\n'.join(w.log('sshd_jump').splitlines()[-9:]))
