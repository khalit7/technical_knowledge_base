"""The course's world for lesson 4: Ben with a home of his own, a second resolver (192.0.2.54, the one Ben's provider runs), a computer that answers every DNS question
with an error (192.0.2.55), and nothing at 192.0.2.99. Nothing of the world's files is changed. sources.py stands in for the source of chat.test where more kinds of entries are needed."""
import netw
from netw import *

netw.NETS['ben'] = '192.168.1.0/24'; netw.GATE['ben'] = '192.168.1.1'
netw.COMPUTERS.update({'ben': [('ben', '192.168.1.20')], 'benrouter': [('ben', '192.168.1.1'), ('line', '198.51.100.8')], 'resolver2': [('names', '192.0.2.54')], 'broken': [('names', '192.0.2.55')]})
netw.WHO.update({'192.0.2.54': "Ben's resolver", '192.0.2.55': 'broken resolver', '198.51.100.8': "Ben's router"})
MINE = os.path.dirname(os.path.realpath(__file__))
OLD, NEW, SOURCE = '203.0.113.10', '203.0.113.77', '192.0.2.30'


class Names(World):
    def __init__(s, *parts):
        super().__init__(*parts, 'ben', 'benrouter', 'resolver2', 'broken')
        s._in('benrouter', 'ip route replace default via 198.51.100.1'); s._in('benrouter', home_rules(7200)); s._in('benrouter', f'tc qdisc replace dev line root netem delay {ONE_WAY}ms limit 20000')
        s._in('middle', 'nft insert rule ip mid through ip daddr 192.0.2.99 counter drop')                    # nobody answers there, and nobody says so
        import unbound_conf as u
        os.makedirs(f'{RUN}/state/two', exist_ok=True); open(f'{RUN}/state/two/unbound.conf', 'w').write(u.text(RUN).replace('192.0.2.53', '192.0.2.54').replace('/unbound.ctl', '/two/unbound.ctl'))
        s.procs['resolver2'] = p = s.spawn('resolver2', ['unbound', '-d', '-c', f'{RUN}/state/two/unbound.conf'], log=f'{RUN}/log/resolver2.log'); s.wait('resolver2', None, 53, p, 'resolver2'); s.run('resolver2', 'dig @192.0.2.54 . NS')
        s.procs['broken'] = p = s.spawn('broken', [PY, f'{MINE}/broken.py'], log=f'{RUN}/log/broken.log'); s.wait('broken', None, 53, p, 'broken')
        s.asks('192.0.2.53'); s.dns('chat.test', OLD, 60)                                                # the entries of the run before are still in the container
        for c in ('laptop', 'ben'): s.run(c, 'ping -c 2 -i .3 192.0.2.53')                                    # the very first packet over a new line can get lost in this world; the story starts after it

    def asks(s, *resolvers, options=''):
        """whom the computers ask from now on; with the system's usual waiting times (the world shortens them)"""
        open('/etc/resolv.conf', 'w').write(''.join(f'nameserver {r}\n' for r in resolvers) + (options + '\n' if options else ''))

    def bens(s, command):
        """a command on Ben's laptop, which asks the other resolver (all computers of the world share one file, so it is changed for this command only)"""
        old = open('/etc/resolv.conf').read(); s.asks('192.0.2.54'); o = s.run('ben', command); open('/etc/resolv.conf', 'w').write(old); return o

    def dig(s, name='chat.test', at='', c='laptop'):
        """(address or None, seconds left, status, ms)"""
        o = s.run(c, f'dig {("@" + at) if at else ""} {name}').out; a = re.search(rf'^{re.escape(name)}\.\s+(\d+)\s+IN\s+A\s+(\S+)', o, re.M)
        soa = re.search(r'^\S+\s+(\d+)\s+IN\s+SOA', o, re.M); st = re.search(r'status: (\w+)', o); ms = re.search(r'Query time: (\d+)', o)
        return dict(address=a[2] if a else None, left=int(a[1]) if a else int(soa[1]) if soa else None, status=st[1] if st else 'no answer', ms=int(ms[1]) if ms else None)

    def forget_names(s): s.resolver('flush_zone test')


def row(r): return dict(t=round(r['t'], 1), frm=r['frm'], to=r['to'], bytes=r['bytes'], what=r['what'])
def questions(rows, me='resolver'): return [r for r in rows if r['frm'] == me and 'question' in r['what']]
