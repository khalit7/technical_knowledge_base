"""Records what the world's server does with every row of up to three steps that the live box offers: out/box.json.  S=box.py sh lesson11/run.sh
A step is a purchase (key none, order-7 or order-8; 20 or 50 credits) or w, 25 hours later. Kept for each row: status, body, whether the answer is an old one, and the balance after the last step."""
import json
from world11 import *
if __name__ == '__main__':
    with World11(delay=0) as w:
        o = w.run('laptop', [PY, H + '/box_client.py'], timeout=300); assert not o.code, o.err[-3000:]
        res = json.loads(o.out); json.dump(res, open('/out/box.json', 'w'), separators=(',', ':')); print(len(res), 'rows of steps;', sorted({r[0] for v in res.values() for r in v['answers']}))
