"""Lesson 20: the jump host shows another key than last time (set up again, or somebody in between)."""
from fail import *
import ssh_world
head(20, 'host key changed')
with World('jump') as w: ssh_world.setup(w); w.show('laptop', 'ssh jump hostname'); w.stop('sshd_jump'); known = open('/root/.ssh/known_hosts').read(); ssh_world.host_key('jump', new=True); ssh_world.setup(w); open('/root/.ssh/known_hosts', 'w').write(known); w.show('laptop', 'ssh jump hostname'); w.show('laptop', 'ssh-keygen -R jump.test', label='ssh-keygen -R jump.test     (only after asking the owner for the new fingerprint)')
