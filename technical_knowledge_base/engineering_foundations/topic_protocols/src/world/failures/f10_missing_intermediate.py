"""Lesson 7: the server does not send the certificate in the middle."""
from fail import *
head(7, 'the server does not send the certificate in the middle')
with World('front', 'app') as w:
    w.start_front(cert='incomplete'); curl(w); python(w); w.show('laptop', "openssl s_client -connect chat.test:443 -servername chat.test -verify_hostname chat.test </dev/null 2>&1 | grep -E '^verify error|^Verif|^ [0-9] s:|^   i:' | sort -u", label='openssl s_client -connect chat.test:443 -verify_hostname chat.test')
