"""How often does the concurrency test catch the broken spend? (lesson 3, sections 3 and 8)
The same race as test_spend.py, repeated many times on one Postgres container (fresh user each time), both ways of
spending; and the fakes the same number of times. Usage: python race_rate.py <out.json> [runs]"""
import asyncio
import json
import sys
import time

import asyncpg

import conftest
from spend import FakeStore, PgStore
from test_spend import race

RUNS = int(sys.argv[2]) if len(sys.argv) > 2 else 200


async def main(dsn):
    pool = await asyncpg.create_pool(dsn, min_size=10, max_size=10)
    out = {}
    for name, mk in (("postgres", lambda: PgStore(pool)), ("fake", FakeStore), ("fake_pause", lambda: FakeStore(pause=True))):
        for how in ("read_then_write", "one_statement"):
            res, t = [], time.perf_counter()
            for _ in range(RUNS):
                res.append(await race(mk(), how))
            caught = sum(r != (10, 0) for r in res)
            out[f"{name}.{how}"] = {"runs": RUNS, "caught": caught, "charged": sorted({r[0] for r in res}),
                                    "charged_counts": {str(c): sum(r[0] == c for r in res) for c in sorted({r[0] for r in res})},
                                    "final_balances": sorted({r[1] for r in res}),
                                    "final_balance_median": sorted(r[1] for r in res)[RUNS // 2],
                                    "charged_median": sorted(r[0] for r in res)[RUNS // 2],
                                    "seconds": round(time.perf_counter() - t, 2)}
            print(name, how, out[f"{name}.{how}"], flush=True)
    await pool.close()
    return out


gen = conftest.pg_dsn.__wrapped__()
dsn = next(gen)
try:
    res = asyncio.run(main(dsn))
finally:
    gen.close()
json.dump({"setup": f"The race of test_spend.py (50 spends released together by asyncio.gather against a balance of 10), "
                    f"{RUNS} times each, on one Postgres 17.6 container from testcontainers (cores 8 and 9) through a pool "
                    f"of 10 connections, a fresh user each time; and on the two fakes.",
           "date": time.strftime("%Y-%m-%d"), "conftest_times": conftest.TIMES, "results": res},
          open(sys.argv[1], "w"), indent=1)
