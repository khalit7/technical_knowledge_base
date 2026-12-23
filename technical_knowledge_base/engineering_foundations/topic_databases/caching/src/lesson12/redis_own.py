"""A Redis of our own for the runs of lesson 12: started in a folder of its own, stopped by its process id. Nothing is written to disk."""
import os, socket, subprocess, time
import redis
BIN = os.path.expanduser('~/kb_data/db/env/bin/redis-server')


class Redis:
    def __init__(self, port, folder, *more):
        self.port, folder = port, os.path.expanduser(folder)
        with socket.socket() as s:
            s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1); s.bind(('127.0.0.1', port))      # fails if somebody uses the port
        os.makedirs(folder, exist_ok=True)
        self.p = subprocess.Popen([BIN, '--port', str(port), '--bind', '127.0.0.1', '--dir', folder, '--save', '', '--appendonly', 'no', *more], stdout=open(folder + '/redis.log', 'w'), stderr=subprocess.STDOUT)
        for _ in range(100):
            try: self.client().ping(); break
            except redis.ConnectionError: time.sleep(.05)
        else: raise RuntimeError('Redis did not start: see ' + folder)
    def client(self, **k): return redis.Redis(port=self.port, decode_responses=True, **k)
    def version(self): return self.client().info('server')['redis_version']
    def __enter__(self): return self
    def __exit__(self, *a): self.p.terminate(); self.p.wait(10)
