import multiprocessing as mp, signal, sys

def mine(number, frame): pass

def look(method):
    h = signal.getsignal(signal.SIGTERM)
    print(method, "worker, handler for TERM:", getattr(h, "__name__", None) or h.name, flush=True)

if __name__ == "__main__":
    signal.signal(signal.SIGTERM, mine)
    for method in ("fork", "forkserver", "spawn"):
        p = mp.get_context(method).Process(target=look, args=(method,)); p.start(); p.join()
