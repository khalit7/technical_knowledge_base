"""Lesson 6: the same question without and with TLS, read by a listener on the middle router; and the small key agreement of the README beside the real one."""
import re
from netw import *
from by_hand import BODY, key_agreement
def readable(rows): return sorted({m.decode() for r in rows if r.get('payload') for m in re.findall(rb'[\x20-\x7e]{8,}', r['payload'])}, key=len, reverse=True)
if __name__ == '__main__':
    head(6, 'what a listener on the way sees')
    with World('front', 'app') as w:
        w.run('laptop', 'dig chat.test')
        for url in ('http://chat.test', 'https://chat.test'):
            cap = w.capture('middle', filt='tcp'); w.run('laptop', ['curl', '-s', url + '/v1/messages', '--json', BODY]); rows = cap.stop(); T = readable(rows)
            print(f'\n{url}: {len(rows)} packets, {sum(r["bytes"] for r in rows)} bytes'); print('  the question can be read:', any('What colour' in t for t in T), '| the answer:', any('is blue' in t for t in T), '| the name chat.test:', any('chat.test' in t for t in T))
            print('  readable pieces of text:', T[:5]); 
            if url.startswith('https'): print(); print_rows(rows)
        print(); o = w.run('laptop', "openssl s_client -connect chat.test:443 -servername chat.test -brief </dev/null"); print('laptop$ openssl s_client -connect chat.test:443 -brief'); print(o)
        k = key_agreement(); print(f'\nby hand: public p = {k["public"]["p"]}, g = {k["public"]["g"]}; the laptop sends {k["laptop sends"]}, the server {k["server sends"]}; both get {k["both get"]}, which was never sent')
