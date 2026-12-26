"""The world with the chat service of this lesson: with World8() as w. Everything else is ../../src/world/netw.py."""
import os, sys
sys.path.insert(0, '/world')
from netw import *
H = os.path.dirname(os.path.realpath(__file__))
class World8(World):
    def __init__(s, **k): super().__init__('front', 'app', **k)
    def start_app(s):
        s.procs['app'] = p = s.spawn('app', [PY, H + '/service.py'], log=f'{RUN}/log/app.log'); s.wait('app', 8000, None, p, 'app')
    def reset(s): s.run('app', 'curl -s -X POST http://127.0.0.1:8000/reset')
