"""What happens when the version counter of section 5 is thrown out of Redis (part 'version counter thrown out' of l12.json).
The reader and the rename use the counter as race.py does ('version'). We delete the counter ourselves; an eviction does the same to it."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from redis_own import Redis
import store
with Redis(55612, '~/kb_data/db/lessons/l12/redis') as R:
    r = R.client(); title = ['Cooking rice']; key = lambda: 'chats:1:v' + (r.get('version:1') or '0')
    def show():
        k = key(); v = r.get(k)
        if v is None: v = title[0]; r.set(k, v, ex=300); return [k, 'miss', v]
        return [k, 'hit', v]
    def rename(t): title[0] = t; r.incr('version:1')
    out = [show()]; rename('Brown rice'); out.append(show()); rename('Rice again'); out.append(show()); r.delete('version:1'); out.append(show()); rename('Rice, new'); out.append(show())
store.put({'version counter thrown out': out}); print(out)
