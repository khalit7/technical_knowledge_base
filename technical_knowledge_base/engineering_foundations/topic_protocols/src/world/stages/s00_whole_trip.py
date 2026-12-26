"""Lesson 0: one question from Send to the last word piece, timed part by part, then the same with a connection that is already open."""
import json, sys
from netw import *
from by_hand import whole_trip
ASK = r'''
import http.client, json, socket, ssl, sys, time
ms = lambda: (time.perf_counter() - t0) * 1000
def ask(c, first=None):
    c.request('POST', '/v1/messages', json.dumps({'question': 'What colour is the sky?', 'stream': True}, separators=(',', ':')), {'Content-Type': 'application/json'})
    r, at = c.getresponse(), []
    for line in r:
        if line.startswith(b'data: {"text"'): at.append((round(ms(), 1), json.loads(line[6:])['text']))
    return at
context = ssl.create_default_context(); t0 = time.perf_counter(); address = socket.gethostbyname('chat.test'); T = {'name': ms()}
s = socket.create_connection((address, 443)); s.setsockopt(socket.IPPROTO_TCP, socket.TCP_NODELAY, 1); T['connection'] = ms()
tls = context.wrap_socket(s, server_hostname='chat.test'); T['key'] = ms()
c = http.client.HTTPSConnection('chat.test'); c.sock = tls; T['pieces'] = ask(c)
time.sleep(.3); t0 = time.perf_counter(); T['again'] = ask(c); print(json.dumps(T))
'''
if __name__ == '__main__':
    head(0, 'the whole trip once')
    with World('front', 'app') as w:
        w.run('laptop', 'dig +short login.test; dig +short chat.test')             # the resolver has the answer already
        runs = []
        for i in range(5):
            cap = w.capture('laptop'); o = w.run('laptop', [PY, '-c', ASK])
            if o.code: sys.exit(str(o))
            runs.append((json.loads(o.out), cap.stop()))
        runs.sort(key=lambda r: r[0]['pieces'][0][0]); T, rows = runs[2]
        first, again = [r for r in rows if r['t'] < T['pieces'][-1][0] + 60], [r for r in rows if r['t'] >= T['pieces'][-1][0] + 200]
        print('median of 5 runs, milliseconds; in brackets the part by hand')
        H = whole_trip(); last = 0
        for k in ('name', 'connection', 'key'): print(f'{k:<12} ready at {T[k]:7.1f}   took {T[k] - last:6.1f}   ({H["parts"][k]})'); last = T[k]
        for i, (t, p) in enumerate(T['pieces']): print(f'{p!r:<12} here at  {t:7.1f}   {"took " + format(t - last, "6.1f") if not i else "":<15} ({H["pieces"][i]})'); last = t
        print('again, on the open connection'); [print(f'{p!r:<12} here at  {t:7.1f}   {"":<15} ({H["again"][i]})') for i, (t, p) in enumerate(T['again'])]
        print('trips until the first word piece:', trips([r for r in first if r['t'] <= T['pieces'][0][0] + 5]), 'by hand', H['trips'], '; again:', trips([r for r in again if r['t'] - again[0]['t'] <= T['again'][0][0] + 5]), 'by hand', H['trips again'])
        print(); print_rows(first)
