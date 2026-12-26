"""The world with this lesson's chat service and model: with World10() as w. Everything else is ../../../src/world/netw.py."""
import json, os, sys, time
sys.path.insert(0, '/world')
from netw import *
H = os.path.dirname(os.path.realpath(__file__))
# 90 words, one each second: the long answer of this lesson
TEXT = "Sunlight looks white, but it is a mixture of all colours. On its way it passes through the air and meets very small particles, the molecules. They send the light on in all directions, and do this much more with blue light than with red. So the blue part of the sunlight reaches your eye from every side of the sky, and the red part comes straight from the sun. In the evening the way through the air is longer, and little blue is left, so the sun looks red."
WORDS = [(' ' if i else '') + x for i, x in enumerate(TEXT.split())]
SHORT = ['The', ' sky', ' is', ' blue', '.']
QUESTION = 'Why is the sky blue?'
BODY = json.dumps({'question': QUESTION}, separators=(',', ':')); STREAM = json.dumps({'question': QUESTION, 'stream': True}, separators=(',', ':'))
class World10(World):
    def __init__(s, **front):
        s.front = front; s.app10(); [os.remove(f'{RUN}/log/{f}') for f in ('nginx_access.log', 'nginx_error.log') if os.path.exists(f'{RUN}/log/{f}')]; super().__init__('front', 'app', 'model'); s.run('laptop', 'dig chat.test; dig chat.test AAAA')      # the resolver has the name already
    def start_front(s, **k): super().start_front(**dict(s.front, **k))
    def start_app(s): s.procs['app'] = p = s.spawn('app', [PY, H + '/service.py'], log=f'{RUN}/log/app.log'); s.wait('app', 8000, None, p, 'app')
    def start_model(s): s.procs['model'] = p = s.spawn('model', [PY, H + '/service.py', 'model'], log=f'{RUN}/log/model.log'); s.wait('model', 9000, None, p, 'model')
    def app10(s, **o): os.makedirs(f'{RUN}/state', exist_ok=True); json.dump(o, open(f'{RUN}/state/app10.json', 'w'))
    def logs(s, t0):
        """what app and model wrote, seconds since t0; and the front proxy's own lines"""
        L = sorted((round(float(l.split(' ', 1)[0]) - t0, 2), l.split(' ', 1)[1].strip()) for f in ('app', 'model') if os.path.exists(f'{RUN}/log/{f}.log') for l in open(f'{RUN}/log/{f}.log') if l[:1] == '1' and l[:10].isdigit())
        a = [l.strip() for l in open(f'{RUN}/log/nginx_access.log')]; e = [l.split(': *')[-1].strip().split(' ', 1)[-1] for l in open(f'{RUN}/log/nginx_error.log')] if os.path.exists(f'{RUN}/log/nginx_error.log') else []
        return dict(programs=[l for l in L if l[0] >= -.5], front=a, front_errors=e)
