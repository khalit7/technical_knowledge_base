"""Every setting of the live box against the world, at a tenth of the time:  S=box.py sh lesson10/run.sh   writes /out/box.json"""
import itertools
from world10 import *
P, F, A, T, L, S = [25, 95, 150, 600], [20, 60, 120, 300], [45, 100, 180], [2, 40, 70, 130], [10, 48], ['whole', 'words', 'signs']
out = []
for f in F:
    with World10(read_timeout=f'{f * 100}m') as w:
        w.show('laptop', 'curl -s http://chat.test/health')
        cases = [dict(program=p, front=f, app=a, think=t, write=l, send=s) for p, a, t, l, s in itertools.product(P, A, T, L, S)]
        o = w.run('laptop', [PY, f'{H}/box_client.py'], timeout=500, stdin=json.dumps(cases)); print(f, o.code, o.err[-500:], round(o.ms / 1000), 's', flush=True); out += json.loads(o.out)
json.dump(out, open('/out/box.json', 'w'), separators=(',', ':')); print(len(out))
