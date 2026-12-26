"""Lesson 7: the certificate is for another name."""
from fail import *
head(7, 'the certificate is for another name')
with World('front', 'app') as w:
    w.start_front(cert='wrong_name'); curl(w); python(w); w.show('laptop', "openssl s_client -connect chat.test:443 -servername chat.test -verify_hostname chat.test </dev/null 2>&1 | grep -E '^verify error|^Verif|^ [0-9] s:|^   i:' | sort -u", label='openssl s_client -connect chat.test:443 -verify_hostname chat.test')
