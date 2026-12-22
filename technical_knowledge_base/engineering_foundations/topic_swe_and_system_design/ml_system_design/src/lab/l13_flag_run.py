"""Sections 1, 2 and 4 on the app's own Postgres: load 20,000 synthetic conversations with their labels, build the training
table with SQL, train, start the flag service, then replay 20,000 new conversations as they stand at the moment of the
decision. Writes ../runs/l13_flag.json. CPU only, no GPU used. Run by l13_runs.py under the docker lock."""
import asyncio
import json
import os
import pickle
import subprocess
import sys
import time

import aiohttp
import asyncpg
import numpy as np
import sklearn

import l13_model as M
import l13_synth as S

HERE = os.path.dirname(os.path.abspath(__file__))
DSN = "postgresql://app:app@127.0.0.1:55432/app"
BASE_C, BASE_M = 1_000_000, 10_000_000
SEED = 21                                    # the middle of the three data sets of l13_offline.py by the cost of the skew

TRAIN_SQL = r"""
SELECT l.needs,
       count(*) AS user_msgs,
       (array_agg(m.content ORDER BY m.id DESC))[1] ~* '\m(still|again)\M' AS says_still,
       bool_or(m.content ~* '\m(person|human)\M') AS asks_person,
       bool_or(m.content ~* '\mcharged\M') AS charge
FROM labels l JOIN messages m ON m.conversation_id = l.conversation_id
WHERE m.role = 'user' {as_of}
GROUP BY l.conversation_id, l.needs ORDER BY l.conversation_id"""
AS_OF = "AND m.id <= l.at_message_id"        # only what the app knew when it decided


async def load(c, convs, first_c, first_m, upto_at):
    cs, ms, ls, mid = [], [], [], first_m
    for i, x in enumerate(convs):
        cid = first_c + i
        cs.append((cid, 1 + i % 10000, "synthetic"))
        for j, (r, t) in enumerate(x["msgs"]):
            if j == x["at"] + 1:                     # the last row before the pause: the reply to the last message
                ls.append((cid, mid, x["needs"]))
            if not upto_at or j <= x["at"] + 1:
                ms.append((mid, cid, r, t, 0))
            mid += 1
    await c.copy_records_to_table("conversations", records=cs, columns=["id", "user_id", "title"])
    await c.copy_records_to_table("messages", records=ms, columns=["id", "conversation_id", "role", "content", "tokens"])
    await c.copy_records_to_table("labels", records=ls, columns=["conversation_id", "at_message_id", "needs"])
    return mid


async def training_table(c, as_of, lo, hi):
    q = TRAIN_SQL.format(as_of=(AS_OF if as_of else "") + f" AND l.conversation_id BETWEEN {lo} AND {hi}")
    rows = await c.fetch(q)
    return np.array([[float(v) for v in r[1:]] for r in rows]), np.array([r[0] for r in rows])


async def ask(ids, workers):
    out, ms = [None] * len(ids), [0.0] * len(ids)
    async with aiohttp.ClientSession(connector=aiohttp.TCPConnector(limit=workers)) as s:
        it = iter(range(len(ids)))

        async def w():
            for i in it:
                t = time.perf_counter()
                async with s.post(f"http://127.0.0.1:58095/flag/{ids[i]}") as r:
                    assert r.status == 200, await r.text()
                    out[i] = await r.json()
                ms[i] = (time.perf_counter() - t) * 1000
        await asyncio.gather(*[w() for _ in range(workers)])
    return out, ms


def serve(count, model):
    env = {**os.environ, "COUNT": count, "MODEL": model, "DSN": DSN, "OMP_NUM_THREADS": "1", "PYTHONDONTWRITEBYTECODE": "1"}
    return subprocess.Popen(["taskset", "-c", "15", sys.executable, "-m", "uvicorn", "l13_service:app", "--app-dir", HERE, "--port", "58095",
                             "--log-level", "warning"], env=env)


async def ready():
    async with aiohttp.ClientSession() as s:
        for _ in range(200):
            try:
                async with s.get("http://127.0.0.1:58095/openapi.json") as r:
                    if r.status == 200:
                        return
            except aiohttp.ClientError:
                await asyncio.sleep(0.1)
    raise RuntimeError("flag service did not start")


async def run(big):
    n = 20000
    train, live = S.make(n, SEED), S.make(n, SEED + 1)
    y = np.array([x["needs"] for x in live])
    c = await asyncpg.connect(DSN)
    await c.execute("CREATE TABLE labels (conversation_id bigint, at_message_id bigint, needs int)")
    nm = await load(c, train, BASE_C, BASE_M, upto_at=False)
    await c.execute("ANALYZE messages")
    X, yt = await training_table(c, True, BASE_C, BASE_C + n - 1)
    Xw, _ = await training_table(c, False, BASE_C, BASE_C + n - 1)
    assert (X == M.table(train)[0]).all() and (Xw == M.table(train, whole=True)[0]).all()     # SQL and Python agree
    t = time.perf_counter()
    a = M.fit(X, yt)
    fit_s = time.perf_counter() - t
    b = M.fit(Xw, yt)
    path = os.path.join(big, "model.pkl")
    pickle.dump({"a": a, "b": b}, open(path, "wb"))
    first = BASE_C + n
    await load(c, live, first, nm, upto_at=True)       # the live conversations, as they stand when the app must decide
    await c.execute("ANALYZE messages")
    ids = list(range(first, first + n))
    res = {"train_n": n, "live_n": n, "seed": SEED, "sklearn": sklearn.__version__, "fit_ms": round(fit_s * 1000, 1),
           "coef": dict(zip(M.NAMES, [round(float(v), 3) for v in a.coef_[0]])), "intercept": round(float(a.intercept_[0]), 3)}
    example = next(i for i, x in enumerate(live) if x["at"] == 4 and not x["needs"] and M.features(x)[1:] == [0, 0, 0])
    warn = next(i for i, x in enumerate(live) if x["at"] == 6 and not x["needs"] and M.features(x)[1:] == [0, 0, 0])
    for count in ("user", "rows"):
        p = serve(count, path)
        try:
            await ready()
            out, _ = await ask(ids, 8)
            lat = []
            for _ in range(3):
                _, ms = await ask(ids[:2000], 1)
                ms.sort()
                lat.append({"p50": round(ms[1000], 2), "p99": round(ms[1980], 2)})
        finally:
            p.terminate()
            p.wait(15)
        f = np.array([o["flag"] for o in out])
        if count == "user":
            now = np.array([o["shadow_flag"] for o in out])         # B as it stood at the pause, counting as in training
        res[count] = {**M.bill(f, y), "latency_ms": lat, "example3": out[example], "example4": out[warn]}
        if count == "user":
            res["shadow_b"] = M.bill(np.array([o["shadow_flag"] for o in out]), y)
            res["disagree"] = int((f != np.array([o["shadow_flag"] for o in out])).sum())
    Xl, _ = M.table(live)
    # B asked a second time, when the same conversations are over: too late for the user, so the bill does not count it
    late = b.predict_proba(M.table(live, whole=True)[0])[:, 1] > M.THRESHOLD
    res["b_missed_then_flagged_at_the_end"] = int((late & ~now & (y == 1)).sum())
    res["nothing"], res["rule"] = M.bill(np.zeros(n), y), M.bill(Xl[:, 2] > 0, y)
    # both models scored offline, on 20,000 held-out finished conversations, each with the query it was trained with
    held = S.make(n, SEED + 2)
    top = await c.fetchval("SELECT max(id) FROM messages")
    await load(c, held, first + n, top + 100_000, upto_at=False)
    for k, m, as_of in (("offline_a", a, True), ("offline_b", b, False)):
        Z, yh = await training_table(c, as_of, first + n, first + 2 * n - 1)
        res[k] = M.bill(m.predict_proba(Z)[:, 1] > M.THRESHOLD, yh)
    await c.close()
    return res


if __name__ == "__main__":
    print(json.dumps(asyncio.run(run(sys.argv[1])), indent=1))
