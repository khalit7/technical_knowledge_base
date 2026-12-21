"""Shared fixtures for lesson 3's tests on the app (the SWE course's running world).
The app's code is imported from the world (src/world/app/v3), never copied. Postgres comes from testcontainers:
one throwaway container per test session, the world's schema loaded into it (no seed), stopped at the end."""
import os
import sys
import time
from pathlib import Path

import pytest

WORLD = Path(__file__).resolve().parents[3] / "src" / "world"
sys.path[:0] = [str(WORLD / "app" / "v3"), str(WORLD), str(Path(__file__).parent)]
PG_IMAGE = "postgres:17.6@sha256:00bc86618629af00d2937fdc5a5d63db3ff8450acf52f0636ec813c7f4902929"
TIMES = {}   # filled for l3_runs.py: seconds to start the container and to load the schema


@pytest.fixture(scope="session")
def pg_dsn():
    """A fresh Postgres 17.6 in a container, with the app's schema, for the whole test session."""
    from testcontainers.community.postgres import PostgresContainer
    import asyncpg, asyncio
    t0 = time.perf_counter()
    pg = (PostgresContainer(PG_IMAGE, username="app", password="app", dbname="app", driver=None)
          .with_name(f"swe-l3-pg-{os.getpid()}")
          .with_kwargs(mem_limit="1g", nano_cpus=2_000_000_000, cpuset_cpus="8,9"))
    with pg:
        dsn = pg.get_connection_url()
        TIMES["container_start_s"] = time.perf_counter() - t0

        async def load():
            conn = await asyncpg.connect(dsn)
            await conn.execute((WORLD / "app" / "schema.sql").read_text())
            await conn.close()
        t1 = time.perf_counter()
        asyncio.run(load())
        TIMES["schema_s"] = time.perf_counter() - t1
        yield dsn


def pytest_sessionfinish(session, exitstatus):
    out = os.environ.get("L3_TIMES_OUT")
    if out and TIMES:
        import json
        Path(out).write_text(json.dumps(TIMES))
