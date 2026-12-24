"""Part D of PLAN.md: requests that arrive at random moments; every stage runs at the same time as the others, each request waits where it has to. Needs wren's server.
Three processes, so that no stage of this program slows another: search (with the arrivals), reranker, and the client that reads wren's answers. The clock (perf_counter) is the same for all.
Usage: load.py <claims the reranker may take at once; 0: no reranker> <rate> ... ; a rate of 0 means: all 1,000 at the same moment. Writes ~/kb_data/rag/l20/load-<at once>-<rate>.json"""
import asyncio, multiprocessing as mp, queue, re, threading
from common import *
ALL = s.test + s.train; clock = time.perf_counter
def reranker(todo, prompts, ready, most):
    R = Rerank() if most else lambda jobs: [l for _, l in jobs]      # 0: no reranker on the card, the merged list goes straight on
    S = Search()
    for q in s.train[:20]: R([(s.claims[q], S(s.claims[q])[0][:10])])
    ready.set()
    while True:
        b = [todo.get()]
        while b[-1] is not None and len(b) < max(1, most):
            try: b.append(todo.get_nowait())
            except queue.Empty: break
        end = b[-1] is None; b = [x for x in b if x is not None]
        if b:
            a = clock(); new = R([(s.claims[q], l) for _, q, l, _ in b]); z = clock()
            for (i, q, l, row), n in zip(b, new): prompts.put((i, prompt(q, n[:3]), {**row, 'rerank from': a, 'rerank to': z, 'together': len(b)}))
        if end: prompts.put(None)
def client(prompts, done, ready):
    async def send(i, p, row):
        b = body(p, salt=f'{row["tag"]}-{i}').encode(); rd, wr = await asyncio.open_connection('127.0.0.1', PORT['wren'], limit=2**20)
        wr.write(b'POST /v1/chat/completions HTTP/1.1\r\nHost: x\r\nContent-Type: application/json\r\nConnection: close\r\nContent-Length: %d\r\n\r\n' % len(b) + b); n = 0; ok = False
        while True:
            l = await rd.readline()
            if not l: break
            if l.startswith(b'HTTP/1.1'): ok = b' 200 ' in l
            if l.startswith(b'data: ') and b'"content":"' in l and b'"content":""' not in l: n += 1; row['last'] = clock(); row.setdefault('first', row['last'])
        wr.close(); assert ok and n, (row, n); row['pieces'] = n; done.put((i, row))
    async def main():
        loop = asyncio.get_running_loop(); jobs = set(); ready.set()
        while True:
            x = await loop.run_in_executor(None, prompts.get)
            if x is None: await asyncio.gather(*jobs); jobs.clear(); done.put(None); continue
            t = asyncio.create_task(send(*x)); jobs.add(t)
    asyncio.run(main())
def server():
    """vLLM's own sums: seconds between tokens and how many, for a check of the client's clock"""
    c = http.client.HTTPConnection('127.0.0.1', PORT['wren'], timeout=30); c.request('GET', '/metrics'); t = c.getresponse().read().decode(); g = lambda k: sum(float(x) for x in re.findall(rf'^vllm:{k}(?:{{[^}}]*}})? (\S+)$', t, re.M))
    return {k: g(k) for k in ('inter_token_latency_seconds_sum', 'inter_token_latency_seconds_count', 'time_to_first_token_seconds_sum', 'time_to_first_token_seconds_count', 'request_queue_time_seconds_sum', 'e2e_request_latency_seconds_sum', 'e2e_request_latency_seconds_count')}
def go(rate, n, seed, S, most, todo, done):
    r = random.Random(seed); qs = r.sample(ALL, n); at = [0.0] * n
    if rate:
        t = 0
        for i in range(n): t += r.expovariate(rate); at[i] = t
    m0 = server(); t0 = clock(); q1 = queue.Queue(); tag = f'{most}-{rate}-{seed}'
    def search():
        while (i := q1.get()) is not None: a = clock(); l = S(s.claims[qs[i]])[0][:10]; todo.put((i, qs[i], l, {'claim': qs[i], 'tag': tag, 'at': t0 + at[i], 'search from': a, 'search to': clock()}))
        todo.put(None)
    w = threading.Thread(target=search); w.start()
    for i, a in enumerate(at):
        d = a - (clock() - t0)
        if d > 0: time.sleep(d)
        q1.put(i)
    q1.put(None); rows = []
    while (x := done.get()) is not None: rows.append(x)
    w.join(); m1 = server(); rows = [{k: v - t0 if isinstance(v, float) else v for k, v in x.items() if k != 'tag'} for _, x in sorted(rows, key=lambda x: x[0])]; assert len(rows) == n
    own = {k: m1[k] - m0[k] for k in m0}; own = {'between tokens, mean s': own['inter_token_latency_seconds_sum'] / max(1, own['inter_token_latency_seconds_count']), 'first token, mean s': own['time_to_first_token_seconds_sum'] / max(1, own['time_to_first_token_seconds_count']), 'whole request, mean s': own['e2e_request_latency_seconds_sum'] / max(1, own['e2e_request_latency_seconds_count'])}
    keep(f'load-{most}-{rate}', {'rate': rate, 'n': n, 'at once': most, 'server': own, 'rows': rows}); F, L = ([x[k] - x['at'] for x in rows] for k in ('first', 'last')); W2 = [x['rerank from'] - x['search to'] for x in rows]
    print(f'at once {most}, rate {rate}: first word p50 {np.median(F):.2f} p95 {np.percentile(F, 95):.2f}; last p50 {np.median(L):.2f} p95 {np.percentile(L, 95):.2f}; wait for the reranker p50 {np.median(W2):.2f}; reranker works {np.mean([x["rerank to"] - x["rerank from"] for x in rows]):.3f} for {np.mean([x["together"] for x in rows]):.1f}; wren alone, whole request: here {np.mean([x["last"] - x["rerank to"] for x in rows]):.3f}, by its own clock {own["whole request, mean s"]:.3f}, between tokens {own["between tokens, mean s"]:.4f}; all done after {max(x["last"] for x in rows):.0f} s, last arrival {at[-1]:.0f} s', flush=True)
if __name__ == '__main__':
    most = int(sys.argv[1]); c = mp.get_context('spawn'); todo, prompts, done = c.Queue(), c.Queue(), c.Queue(); r1, r2 = c.Event(), c.Event()
    P = [c.Process(target=reranker, args=(todo, prompts, r1, most), daemon=True), c.Process(target=client, args=(prompts, done, r2), daemon=True)]; [p.start() for p in P]; S = Search(); [S(s.claims[q]) for q in s.train[:20]]
    for e in (r1, r2):
        while not e.wait(2): assert all(p.is_alive() for p in P)
    for a in sys.argv[2:]: go(float(a) if '.' in a else int(a), 300 if a != '0' else 1000, 20, S, most, todo, done); time.sleep(2)
