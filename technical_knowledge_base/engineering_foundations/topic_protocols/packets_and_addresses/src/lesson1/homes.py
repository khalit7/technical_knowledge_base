"""The world with a second home: Ben's laptop has the same address as Ana's, behind his own router (198.51.100.8). Ana also gets a phone, 192.168.1.21.
Nothing of the world's files is changed: the computers are added before the World is built, and Ben's router gets its rules here."""
import netw
from netw import *

netw.NETS['ben'] = '192.168.1.0/24'
netw.GATE['ben'] = '192.168.1.1'
netw.COMPUTERS.update({
    'phone':     [('home', '192.168.1.21')],
    'ben':       [('ben', '192.168.1.20')],
    'benrouter': [('ben', '192.168.1.1'), ('line', '198.51.100.8')],
})
NAME = {'192.168.1.20': 'laptop', '192.168.1.21': 'phone', '192.168.1.1': 'home router', '198.51.100.7': "Ana's router", '198.51.100.8': "Ben's router",
        '198.51.100.1': 'middle router', '203.0.113.10': 'server'}


class Homes(World):
    def __init__(s, *parts):
        super().__init__('front', 'phone', 'ben', 'benrouter', *parts)
        s._in('benrouter', 'ip route replace default via 198.51.100.1')
        s._in('benrouter', '''nft -f - <<'X'
table ip home {
  chain out {
    type nat hook postrouting priority srcnat
    oifname "line" masquerade
  }
}
X''')
        s._in('benrouter', f'tc qdisc replace dev line root netem delay {ONE_WAY}ms limit 20000')
        for c in ('laptop', 'phone', 'ben'): s._in(c, 'ip route replace default via 192.168.1.1')     # without the world's extra settings for TCP, so that `ip route` prints two plain lines


def row(r, t0=0): return dict(t=round(r['t'] - t0, 1), src=r['src'], dst=r['dst'], hops=r['hops'], bytes=r['bytes'], what=r['what'])
