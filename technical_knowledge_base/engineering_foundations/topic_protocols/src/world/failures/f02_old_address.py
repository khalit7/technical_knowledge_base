"""Lesson 4: chat.test has moved to 203.0.113.77 and the old computer is off, but the resolver still gives the old address until its time (here 10 s) runs out."""
from fail import *
head(4, 'the old address from a cache')
with World('front', 'app') as w:
    w.dns('chat.test', '203.0.113.10', 10); w.resolver('flush chat.test'); w.show('laptop', 'dig +noall +answer chat.test'); w.dns('chat.test', '203.0.113.77', 10); w.refuse('203.0.113.10')
    w.show('laptop', 'dig +noall +answer @192.0.2.30 chat.test', label='dig @192.0.2.30 chat.test     (the source itself)'); w.show('laptop', 'dig +noall +answer chat.test', label='dig chat.test     (the resolver)'); curl(w); time.sleep(10); print('-- ten seconds later'); w.show('laptop', 'dig +noall +answer chat.test'); curl(w)
