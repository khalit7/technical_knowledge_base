"""Where one request's time goes: the app adds up the time spent waiting on each dependency and reports it in the
Server-Timing header (or, for a streamed reply, in the stream's last event), so a client can split its own measured
latency into network and framework (client total minus server total), app code, database, cache and model."""
import time
from contextlib import contextmanager


class Timer:
    def __init__(self):
        self.t0 = time.perf_counter()
        self.parts = {"db": 0.0, "cache": 0.0, "model": 0.0}

    @contextmanager
    def part(self, name):
        t = time.perf_counter()
        try:
            yield
        finally:
            self.parts[name] = self.parts.get(name, 0.0) + (time.perf_counter() - t) * 1000

    def total_ms(self):
        return (time.perf_counter() - self.t0) * 1000

    def split(self):
        """{'app': ms, 'db': ms, 'cache': ms, 'model': ms, 'total': ms}; app is whatever is not a dependency."""
        tot = self.total_ms()
        out = {k: round(v, 3) for k, v in self.parts.items()}
        out["app"] = round(tot - sum(self.parts.values()), 3)
        out["total"] = round(tot, 3)
        return out

    def header(self):
        s = self.split()
        return ", ".join(f"{k};dur={s[k]:.3f}" for k in ("app", "db", "cache", "model") if k == "app" or s[k] > 0)
