"""Lesson 5: the long line takes packets of 1,300 bytes only. If the router may say so, the sender sends smaller ones; if that message is blocked, small things work and large ones hang."""
from fail import *
head(5, 'a packet too big')
get = "curl -sS -m 6 -o /dev/null -w 'status %{http_code}, %{size_download} bytes after %{time_total} s\\n' http://chat.test"
def look(w):
    for c in ('laptop', 'front'): w.run(c, 'ip route flush cache; ip tcp_metrics flush')
    cap = w.capture('front', dev='service', filt='tcp port 80 or icmp'); w.show('laptop', get + '/health'); w.show('laptop', get + '/files/notes.txt'); rows = cap.stop(); D = [r for r in rows if r['frm'] == 'front' and r.get('data')]
    print('sizes of the packets that the front proxy sent, in order:', [r['bytes'] for r in D][:16], '...'); print('messages to it:', sorted({f'{r["frm"]}: {r["what"]}' for r in rows if r['proto'] == 'ICMP' and r['to'] == 'front'}) or 'none', '\n')
for tell in (True, False):
    with World('front', 'app') as w: w.small_line(1300, tell); print('-- the routers', 'say so' if tell else 'do not say so (the message is blocked)'); look(w); w.show('laptop', 'ping -c 1 -W 2 -M do -s 1400 chat.test')
