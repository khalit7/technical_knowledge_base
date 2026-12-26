"""The three name servers of the world once more, with more kinds of entries for chat.test. Started instead of the world's dns_authority.py for the runs `kinds` and `several`."""
import socket, threading, dns.flags, dns.message, dns.rcode, dns.rdatatype, dns.rrset
ENTRIES = {('chat.test.', 'A'): (60, ['203.0.113.10']), ('www.chat.test.', 'CNAME'): (300, ['chat.test.']), ('chat.test.', 'MX'): (300, ['10 mail.chat.test.']), ('mail.chat.test.', 'A'): (300, ['203.0.113.90']),
           ('chat.test.', 'TXT'): (300, ['"domain-check=81f3"']), ('models.chat.test.', 'A'): (60, ['203.0.113.12', '203.0.113.13', '203.0.113.14']), ('chat.test.', 'NS'): (86400, ['ns1.chat.test.']), ('ns1.chat.test.', 'A'): (86400, ['192.0.2.30'])}
def answer(me, wire):
    q = dns.message.from_wire(wire); r = dns.message.make_response(q); name, kind = str(q.question[0].name).lower(), dns.rdatatype.to_text(q.question[0].rdtype); rr = lambda n, ttl, k, *v: dns.rrset.from_text(n, ttl, 'IN', k, *v)
    if me.endswith('.10') and name.endswith('test.'): r.authority.append(rr('test.', 172800, 'NS', 'ns.test.')); r.additional.append(rr('ns.test.', 172800, 'A', '192.0.2.20')); return r
    if me.endswith('.20') and name.endswith('chat.test.'): r.authority.append(rr('chat.test.', 86400, 'NS', 'ns1.chat.test.')); r.additional.append(rr('ns1.chat.test.', 86400, 'A', '192.0.2.30')); return r
    r.flags |= dns.flags.AA
    if (name, 'CNAME') in ENTRIES and kind != 'CNAME': t, v = ENTRIES[name, 'CNAME']; r.answer.append(rr(name, t, 'CNAME', *v)); name = v[0]
    if (name, kind) in ENTRIES: t, v = ENTRIES[name, kind]; r.answer.append(rr(name, t, kind, *v)); return r
    if name not in {n for n, _ in ENTRIES} | {'test.', '.'}: r.set_rcode(dns.rcode.NXDOMAIN)
    r.authority.append(rr('chat.test.' if me.endswith('.30') else 'test.', 30, 'SOA', 'ns.test. admin.test. 1 3600 600 86400 30')); return r
def serve(me):
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM); s.bind((me, 53))
    while True: wire, who = s.recvfrom(4096); s.sendto(answer(me, wire).to_wire(), who)
for a in ('192.0.2.10', '192.0.2.20'): threading.Thread(target=serve, args=(a,), daemon=True).start()
serve('192.0.2.30')
