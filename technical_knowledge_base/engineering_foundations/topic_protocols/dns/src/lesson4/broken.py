"""A name server that is there but cannot do its work: it answers every question with the error SERVFAIL."""
import socket, dns.message, dns.rcode
s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM); s.bind(('192.0.2.55', 53))
while True:
    q, who = s.recvfrom(4096); r = dns.message.make_response(dns.message.from_wire(q), recursion_available=True); r.set_rcode(dns.rcode.SERVFAIL); s.sendto(r.to_wire(), who)
