"""Three name servers in one file, each on its own address: the root (192.0.2.10), test (192.0.2.20) and chat.test's (192.0.2.30).
Each one either knows the answer or names the next server to ask. World.dns(...) changes an answer of the last one."""
import json, os, socket, threading
import dns.flags, dns.message, dns.rcode, dns.rrset
STATE = '/run/world/state/dns.json'
ZONE = {'chat.test.': ('203.0.113.10', 60), 'login.test.': ('203.0.113.20', 300), 'tools.test.': ('203.0.113.30', 300), 'calendar.test.': ('203.0.113.31', 300),
        'painter.test.': ('203.0.113.32', 300), 'jump.test.': ('203.0.113.40', 300), 'customer.test.': ('203.0.113.60', 300)}


def answer(me, wire):
    q = dns.message.from_wire(wire); r = dns.message.make_response(q); name, kind = str(q.question[0].name).lower(), q.question[0].rdtype
    rr = lambda n, ttl, k, v: dns.rrset.from_text(n, ttl, 'IN', k, v)
    zone = dict(ZONE)
    if os.path.exists(STATE): zone.update({k + '.': tuple(v) for k, v in json.load(open(STATE)).items()})
    own = next((z for z in zone if name == z or name.endswith('.' + z)), None)       # chat.test for chat.test and ns1.chat.test
    if me == '192.0.2.10' and name.endswith('test.'):                                # the root: "ask the server of test"
        r.authority.append(rr('test.', 172800, 'NS', 'ns.test.')); r.additional.append(rr('ns.test.', 172800, 'A', '192.0.2.20')); return r
    if me == '192.0.2.20' and own:                                                   # test: "ask the server of that name"
        r.authority.append(rr(own, 86400, 'NS', 'ns1.' + own)); r.additional.append(rr('ns1.' + own, 86400, 'A', '192.0.2.30')); return r
    r.flags |= dns.flags.AA                                                          # "this answer comes from the source"
    top = {'192.0.2.10': '.', '192.0.2.20': 'test.'}.get(me) or own or '.'
    known = {('.', 2): ('root.', 518400, 'NS'), ('root.', 1): ('192.0.2.10', 518400, 'A'), ('test.', 2): ('ns.test.', 172800, 'NS'), ('ns.test.', 1): ('192.0.2.20', 172800, 'A')}
    if own: known.update({(own, 1): (*zone[own], 'A'), (own, 2): ('ns1.' + own, 86400, 'NS'), ('ns1.' + own, 1): ('192.0.2.30', 86400, 'A')})
    hit = known.get((name, kind))
    if hit: r.answer.append(rr(name, hit[1], hit[2], hit[0])); return r
    if name not in {n for n, _ in known}: r.set_rcode(dns.rcode.NXDOMAIN)            # "no such name"; otherwise the name exists, but not with this kind of record
    r.authority.append(rr(top, 30, 'SOA', f'ns.{top} admin.{top} 1 3600 600 86400 30'.replace('..', '.'))); return r


def serve(me):
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM); s.bind((me, 53))
    while True:
        wire, who = s.recvfrom(4096)
        try: s.sendto(answer(me, wire).to_wire(), who)
        except Exception as e: print(me, repr(e), flush=True)


for a in ('192.0.2.10', '192.0.2.20'): threading.Thread(target=serve, args=(a,), daemon=True).start()
serve('192.0.2.30')
