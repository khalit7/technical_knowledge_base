"""Lesson 5: the computer is there, nothing listens on the port: the answer is "no", after one trip."""
from fail import *
head(5, 'connection refused')
with World('front') as w: w.run('laptop', 'dig chat.test'); cap = w.capture('laptop', filt='tcp port 8443'); curl(w, 'https://chat.test:8443/'); print_rows(cap.stop()); python(w, 'https://chat.test:8443/')
