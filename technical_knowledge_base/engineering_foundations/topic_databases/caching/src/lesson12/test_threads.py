"""flight_threads.py (part 'threads' of l12.json): 200 threads that start together, 10 rounds, with the lock and with a lock that does nothing;
in both cases every look into the dict is followed by a pause of 1 ms, so that another thread gets its turn there. Then a load that fails."""
import contextlib, logging, os, sys, threading, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from flight_threads import SingleFlightThreads
import store


class Slow(dict):
    def get(self, k): v = super().get(k); time.sleep(.001); return v


def round_(lock, fail=False):
    f = SingleFlightThreads(); f.running = Slow(); n = []; out = []; go = threading.Barrier(200)
    if not lock: f.lock = contextlib.nullcontext()
    def load(k):
        n.append(1); time.sleep(.4)
        if fail: raise ValueError
        return 'answer'
    def call():
        go.wait()
        try: out.append(f.get('k', load))
        except Exception as e: out.append(type(e).__name__)
    T = [threading.Thread(target=call) for _ in range(200)]; [t.start() for t in T]; [t.join() for t in T]; f.pool.shutdown(); return len(n), sorted(set(out)), len(f.running)


a = [round_(True) for _ in range(10)]
f = round_(True, True)
logging.disable(logging.CRITICAL)      # without the lock, tasks overwrite each other in the dict: expected errors
b = [round_(False)[0] for _ in range(3)]
d = {'threads': 200, 'rounds': 10, 'loads with the lock, most': max(x[0] for x in a), 'answers': a[0][1], 'left': max(x[2] for x in a), 'load fails': f, 'loads without the lock': b}
store.put({'threads': d}); print(d)
