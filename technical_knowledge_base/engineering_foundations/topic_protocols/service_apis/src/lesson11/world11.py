"""The world with the chat service of this lesson: with World11() as w. Everything else is ../../src/world/netw.py."""
import os, sys
sys.path.insert(0, '/world')
from netw import *
H = os.path.dirname(os.path.realpath(__file__))
class World11(World):
    def __init__(s, **k): super().__init__('front', 'app', **k)
    def start_app(s):
        s.procs['app'] = p = s.spawn('app', [PY, H + '/service.py'], log=f'{RUN}/log/app.log'); s.wait('app', 8000, None, p, 'app')
    def set(s, **o): r = s.run('app', ['curl', '-s', '--json', json.dumps(o), 'http://127.0.0.1:8000/set']); assert r.out == 'ok', r     # {} : everything as at the start
