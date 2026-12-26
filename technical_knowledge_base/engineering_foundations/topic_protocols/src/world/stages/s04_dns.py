"""Lesson 4: who knows the address behind a name? The whole way once, the cache, and a name that moves. Takes 70 s because the time of an answer (60 s) is real."""
from netw import *
from by_hand import ttl
def ask(w, name='chat.test'):
    o = w.run('laptop', f'dig +noall +answer +stats {name}'); L = o.out.splitlines(); a = [l.split() for l in L if name in l and ' ' in l.replace('\t', ' ') and not l.startswith(';')]
    return (a[0][4], int(a[0][1])) if a else (None, None), int(next(l for l in L if 'Query time' in l).split()[3])
if __name__ == '__main__':
    head(4, 'DNS: the whole way, the cache, a move')
    with World() as w:
        w.resolver('flush_zone test'); a, b = w.capture('laptop', filt='udp port 53'), w.capture('resolver', filt='udp port 53'); start = time.monotonic(); w.show('laptop', 'dig chat.test'); r1, r2 = a.stop(), b.stop()
        print('\nseen by the laptop: one question, one answer'); print_rows(r1); print('\nseen by the resolver: it asks three servers in turn'); print_rows(r2)
        w.show('laptop', 'dig +noall +stats chat.test | grep "Query time"', label='dig chat.test     (again: the resolver still has it)')
        print('\na name that does not exist, twice')
        for i in range(2):
            b = w.capture('resolver', filt='udp port 53'); o = w.run('laptop', 'dig chatt.test'); r = b.stop()
            print('  ' + next(l for l in o.out.splitlines() if 'status' in l), '|', next(l for l in o.out.splitlines() if 'Query time' in l), '| questions the resolver had to ask:', sum(1 for x in r if x['frm'] == 'resolver' and x['to'] != 'router' and 'question' in x['what']))
        print('\nchat.test moves to 203.0.113.77 after 25 s'); H = ttl(); moved = False
        for t, addr, left in H['asks'][1:]:
            while time.monotonic() - start < t:
                if not moved and time.monotonic() - start >= H['moved at']: w.dns('chat.test', '203.0.113.77'); moved = True
                time.sleep(.05)
            (got, l), ms = ask(w); print(f'  after {t:>2} s: {got}, {l} s left, {ms} ms     by hand: {addr}, {left} s left'); 
        w.show('resolver', 'unbound-control -c /run/world/state/unbound.conf dump_cache | grep -E "test" | grep -vE "^;|^msg| 0$" | head -12', label='unbound-control dump_cache')
