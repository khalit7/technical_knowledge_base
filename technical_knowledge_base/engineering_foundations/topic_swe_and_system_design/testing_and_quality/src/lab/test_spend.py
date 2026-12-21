"""The concurrency test: 50 requests spend one credit each, at the same moment, from a balance of 10.
Exactly 10 must be charged and the balance must end at 0. Run against a fake store, a fake that pauses between read
and write, and real Postgres (testcontainers), with the broken spend (read, check, write) and the app's (one statement)."""
import asyncio
import time

import asyncpg
import pytest

from spend import FakeStore, PgStore

HOW = ["read_then_write", "one_statement"]


async def race(store, how, n=50, balance=10):
    uid = await store.create(balance)
    charged = await asyncio.gather(*[getattr(store, how)(uid) for _ in range(n)])
    return sum(charged), await store.balance(uid)


@pytest.mark.parametrize("how", HOW)
def test_fake_store_charges_exactly_ten(how):
    assert asyncio.run(race(FakeStore(), how)) == (10, 0)


@pytest.mark.parametrize("how", HOW)
def test_pausing_fake_charges_exactly_ten(how):
    assert asyncio.run(race(FakeStore(pause=True), how)) == (10, 0)


@pytest.mark.parametrize("how", HOW)
def test_postgres_charges_exactly_ten(how, pg_dsn, record_property):
    async def run():
        pool = await asyncpg.create_pool(pg_dsn, min_size=10, max_size=10)
        try:
            t0 = time.perf_counter()
            got = await race(PgStore(pool), how)
            record_property("race_s", round(time.perf_counter() - t0, 4))     # the race alone, without the container start
            return got
        finally:
            await pool.close()
    assert asyncio.run(run()) == (10, 0)
