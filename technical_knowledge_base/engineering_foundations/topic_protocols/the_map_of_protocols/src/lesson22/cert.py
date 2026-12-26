"""The atlas's certificate recording: the certificate of chat.test, read as a visitor would (../atlas/wire/out/x509.txt, first command)."""
import measure as m
with m.World22('front', 'app') as w:
    c = 'openssl s_client -connect chat.test:443 -servername chat.test </dev/null 2>/dev/null | openssl x509 -noout -subject -issuer -dates'
    o = w.run('laptop', c, 30); open('/out/x509.txt', 'w').write(f'$ {c}\n{o.out}[exit {o.code}]\n'); print(o.out)
