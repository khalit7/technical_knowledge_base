"""Redis 8.12: the sample as one list for each chat; what a killed server still has under four settings; how long an answered write waits for the disk. About 1 minute."""
from common16 import *
import shutil, signal, subprocess, random, redis
P = 55446; D = W + '/run/redis'; free(P); BIN = os.path.expanduser('~/kb_data/db/env/bin/redis-server'); R = {}; proc = None
def start(fresh=True, *a):
    global proc
    if fresh: shutil.rmtree(D, ignore_errors=True)
    os.makedirs(D, exist_ok=True); proc = subprocess.Popen([BIN, '--port', str(P), '--bind', '127.0.0.1', '--dir', D, '--logfile', D + '/log', '--maxmemory', '1500mb', *a], stdout=subprocess.DEVNULL); wait(P)
    c = redis.Redis(host='127.0.0.1', port=P, decode_responses=True)
    while True:
        try: c.ping(); return c
        except redis.exceptions.BusyLoadingError: time.sleep(.05)
def stop(sig=signal.SIGTERM): proc.send_signal(sig); proc.wait(60)
try:
    c = start(True, '--save', ''); R['version'] = c.info('server')['redis_version']; empty = c.info('memory')['used_memory']; rows = sorted(sample(), key=lambda r: (r[1], r[6], r[0])); pipe = c.pipeline(transaction=False)
    for i, r in enumerate(rows):
        pipe.rpush(f'chat:{r[1]}', json.dumps({'id': r[0], 'sender': r[3], 'body': r[4], 'tokens': r[5], 'sent_at': r[6].isoformat()}, separators=(',', ':'), ensure_ascii=False))
        if i % 10000 == 9999: pipe.execute()
    pipe.execute(); got = c.lrange(f'chat:{CHAT}', -50, -1); assert [json.loads(x)['id'] for x in got][::-1] == json.load(open(H + '/l16.json'))['pg']['chat']['latest 50 ids']
    R['latest 50'] = {'commands': 1, 'items': len(got), 'bytes': sum(len(x.encode()) for x in got), 'whole list, bytes in memory': c.memory_usage(f'chat:{CHAT}', samples=0), 'items in the list': c.llen(f'chat:{CHAT}')}
    R['memory for the sample'] = {'messages': len(rows), 'bytes': c.info('memory')['used_memory'] - empty, 'bytes of the texts and names': sum(len(json.dumps({'id': r[0], 'sender': r[3], 'body': r[4], 'tokens': r[5], 'sent_at': r[6].isoformat()}, separators=(',', ':'), ensure_ascii=False)) for r in rows)}; stop(); print(R, flush=True)
    # killed: 1,000 messages, each answered before the next one is sent
    K = {}
    for name, a in (('default settings', ()), ('appendonly yes, everysec', ('--appendonly', 'yes', '--appendfsync', 'everysec')), ('appendonly yes, always', ('--appendonly', 'yes', '--appendfsync', 'always'))):
        out = []
        for _ in range(3):
            c = start(True, *a); cfg = {k: c.config_get(k)[k] for k in ('save', 'appendonly', 'appendfsync')}; ok = 0
            for i in range(1000): ok += c.rpush('chat:1', f'message {i}') == i + 1
            stop(signal.SIGKILL); c = start(False, *a); out.append({'answered': ok, 'left': c.llen('chat:1')}); stop(signal.SIGKILL)
        K[name] = {'settings': cfg, 'runs': out}
    R['killed'] = K; print(K, flush=True)
    # answered, but is it on the disk? WAITAOF 1 0 waits until the server has flushed what this connection has written
    F = {}; random.seed(16)
    for name in ('everysec', 'always'):
        c = start(True, '--appendonly', 'yes', '--appendfsync', name); w = []
        for i in range(40):
            time.sleep(random.random()); c.rpush('chat:1', f'message {i}'); t = time.perf_counter(); n = c.execute_command('WAITAOF', 1, 0, 5000); w.append((time.perf_counter() - t) * 1000); assert n[0] == 1, n
        w.sort(); F[name] = {'median ms': round(w[20], 1), 'longest ms': round(w[-1], 1), 'shortest ms': round(w[0], 2)}; stop()
    R['from the answer to the disk'] = F
    save('redis', R)
finally:
    if proc and proc.poll() is None: proc.kill(); proc.wait()
    shutil.rmtree(D, ignore_errors=True)
