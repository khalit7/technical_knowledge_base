"""The printed program agent.py, unchanged, against the world's own login server and calendar (../../../src/world/services/), not those of this lesson. Writes out/agent_world.json."""
from measure import *
WORD['ana'] = 'demo-password'
with World('login', 'calendar') as w: r = agent_run(w, open(H + '/agent.py').read())
json.dump(r, open('/out/agent_world.json', 'w'), indent=1); print(r['out'], r['err'], r['last']['status']); assert r['out'].startswith('200')
