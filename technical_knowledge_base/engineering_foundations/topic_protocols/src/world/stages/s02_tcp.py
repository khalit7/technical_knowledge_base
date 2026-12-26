"""Lesson 2: a TCP connection carries the question. Then the same with one packet lost.  Argument: lost"""
import sys
from netw import *
from by_hand import REQUEST, BODY
ASK = r'''
import socket, sys, time
q = sys.argv[1].encode().decode('unicode_escape').encode(); t0 = time.perf_counter(); s = socket.create_connection(('203.0.113.10', 80)); s.sendall(q); got = b''
while b'}' not in got: got += s.recv(4096)
print(round((time.perf_counter() - t0) * 1000)); s.close()
'''
QUESTION = '\r\n'.join(REQUEST) + '\r\n' + BODY
def ask(w): return w.run('laptop', [PY, '-c', ASK, QUESTION.encode('unicode_escape').decode()])
if __name__ == '__main__':
    lost = 'lost' in sys.argv
    head(2, 'the question on a TCP connection' + (', and one packet is lost' if lost else ''))
    with World('front', 'app') as w:
        if lost: w.drop_nth(1, 'up', port=80)                         # the first packet with data on the way up
        a, b = w.capture('laptop'), w.capture('front', filt='tcp port 80'); o = ask(w); r1, r2 = a.stop(), b.stop()
        print('seen by the laptop'); print_rows(r1, seq=True); print('\nseen by the front proxy'); print_rows(r2, seq=True)
        print(f'\nanswer after {o} ms; packets lost on the way: {w.dropped()}; by the laptop: {count(r1)}')
