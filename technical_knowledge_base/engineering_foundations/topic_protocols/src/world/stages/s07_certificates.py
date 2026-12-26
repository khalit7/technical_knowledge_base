"""Lesson 7: the chain of certificates that chat.test shows, and who signed what. The bad ones: failures/f08 to f11."""
from netw import *
if __name__ == '__main__':
    head(7, 'the chain of certificates')
    with World('front') as w:
        w.show('laptop', "openssl s_client -connect chat.test:443 -servername chat.test </dev/null 2>/dev/null | sed -n '/Certificate chain/,/---/p;/Verify return/p'", label='openssl s_client -connect chat.test:443')
        w.show('laptop', "openssl s_client -connect chat.test:443 -servername chat.test </dev/null 2>/dev/null | openssl x509 -noout -subject -issuer -dates -ext subjectAltName,basicConstraints", label='... | openssl x509 -noout -subject -issuer -dates -ext subjectAltName,basicConstraints')
        w.show('laptop', "openssl x509 -in /run/world/pki/root.pem -noout -subject -issuer -dates", label='openssl x509 -in root.pem -noout -subject -issuer -dates     (the one the laptop already has)')
