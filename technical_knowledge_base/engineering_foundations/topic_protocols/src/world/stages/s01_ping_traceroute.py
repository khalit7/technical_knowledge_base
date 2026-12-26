"""Lesson 1: how does a packet find the other computer? ping, traceroute, the tables of next steps, and one packet seen before and after the home router."""
from netw import *
if __name__ == '__main__':
    head(1, 'ping and traceroute')
    with World('front') as w:
        for c in ('laptop', 'router', 'middle'): w.show(c, 'ip route')
        w.show('laptop', 'ping -c 3 203.0.113.10')
        w.show('laptop', 'traceroute -n -q 1 203.0.113.10')
        print('\none ping, seen by the laptop and by the front proxy: the home router puts its own address in place of the laptop\'s, and each router takes 1 from the hops left')
        time.sleep(.3); a, b = w.capture('laptop', filt='icmp'), w.capture('front', filt='icmp'); w.run('laptop', 'ping -c 1 203.0.113.10')
        for who, cap in (('laptop', a), ('front', b)):
            print('seen by', who)
            for r in cap.stop(): print(f'  {r["t"]:6.1f} ms  {r["src"]:>14} -> {r["dst"]:<14} hops left {r["hops"]:<3} {r["bytes"]} bytes  {r["what"]}')
        print('\ntraceroute, packet by packet: hops left 1, 2, 3'); time.sleep(1.5)      # a computer sends few "port not in use" per second
        cap = w.capture('laptop'); w.run('laptop', 'traceroute -n -q 1 -N 1 203.0.113.10')
        for r in cap.stop(): print(f'  {r["t"]:6.1f} ms  {r["src"]:>14} -> {r["dst"]:<14} hops left {r["hops"]:<3} {r["proto"]:<5} {r["what"] or "to port " + str(r["dport"])}')
