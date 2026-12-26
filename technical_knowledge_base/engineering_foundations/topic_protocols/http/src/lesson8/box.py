"""Records what the world's server answers to every request that the live box offers: out/box.json.  S=box.py sh lesson8/run.sh"""
import json
from collections import Counter
from world8 import *
from service import tag
chat2 = {'title': 'Sky', 'pinned': False}
SPEC = dict(methods=['GET', 'POST', 'PUT', 'DELETE'], paths=['/v1/messages', '/v1/message', '/v1/chats', '/v1/chats/2'], kinds=dict(json='application/json', form='application/x-www-form-urlencoded'),
            bodies=dict(question='{"question":"What colour is the sky?"}', title='{"title":"Sky colours"}', text='What colour is the sky?', none=''), ends=['right', 'short', 'long', 'none', 'open'], match=dict(no='', yes=tag(chat2), old='"0a1b2c3d"'), chat2=chat2)
if __name__ == '__main__':
    with World8(delay=0) as w:
        w.model(first_ms=5, gap_ms=1); f = f'{RUN}/state/spec.json'; json.dump(SPEC, open(f, 'w'))
        o = w.run('laptop', [PY, H + '/box_client.py', f], timeout=400); assert not o.code, o.err[-3000:]
        res = json.loads(o.out); kinds = []; index = {}
        for k, v in res.items():
            v = json.dumps(v)
            if v not in kinds: kinds.append(v)
            index[k] = kinds.index(v)
        json.dump(dict(spec=SPEC, answers=[json.loads(k) for k in kinds], index=index), open('/out/box.json', 'w'), indent=0)
        print(len(res), 'requests,', len(kinds), 'different answers'); print(Counter(json.loads(kinds[i])[0][0] if json.loads(kinds[i]) else 'waits' for i in index.values())); [print(k) for k in kinds]
