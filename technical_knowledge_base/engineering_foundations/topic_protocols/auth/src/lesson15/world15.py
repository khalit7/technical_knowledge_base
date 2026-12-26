"""The world with the chat service of this lesson: with World15() as w. Everything else is ../../src/world/netw.py."""
import base64, os, sys
sys.path.insert(0, '/world')
from netw import *
H = os.path.dirname(os.path.realpath(__file__))
class World15(World):
    def __init__(s, **k): super().__init__('front', 'app', **k)
    def start_app(s, port=8000, *more):
        s.procs[f'app{port}'] = p = s.spawn('app', [PY, H + '/service.py', str(port), *more], log=f'{RUN}/log/app{port}.log'); s.wait('app', port, None, p, 'app')
unpack = lambda part: base64.urlsafe_b64decode(part + '=' * (-len(part) % 4))
