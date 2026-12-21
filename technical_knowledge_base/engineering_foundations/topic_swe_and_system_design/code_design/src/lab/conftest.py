"""Shared fixtures for lesson 4's characterization tests of the app's send handler (the SWE course's running world).

The handler under test is a COPY of the world's chatapp/main.py kept in steps/step<N>.py (STEP chooses which; the world's
files are never edited). Its helper modules (db, auth, resilience, timing, metrics) are imported from the world unchanged.
Everything talks over real sockets on 127.0.0.1, so a streamed reply really streams (lesson 3, section 5: an in-process
transport buffers the reply, and a cut then lands before the first token):
  - Postgres 17.6 in a container (testcontainers), the world's schema loaded, no seed; one per test session;
  - the world's model stub, served by uvicorn in a thread of the test process;
  - the app copy, served by uvicorn in another thread, its MODEL_URL pointing at the stub.
The tests are clients over HTTP (httpx), like a user's program."""
import asyncio
import importlib
import os
import socket
import sys
import threading
import time
from pathlib import Path

import pytest

HERE = Path(__file__).resolve().parent
WORLD = HERE.parents[2] / "src" / "world"
sys.path[:0] = [str(WORLD / "app" / "v3"), str(WORLD), str(HERE)]
PG_IMAGE = "postgres:17.6@sha256:00bc86618629af00d2937fdc5a5d63db3ff8450acf52f0636ec813c7f4902929"
STEP = os.environ.get("STEP", "0")
MODULE = os.environ.get("STEP_MODULE", f"steps.step{STEP}")
SECRET = "world-secret-not-for-production"


def free_port():
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


class Served:
    """An ASGI app served by uvicorn in a daemon thread on 127.0.0.1."""

    def __init__(self, app):
        import uvicorn
        self.port = free_port()
        self.server = uvicorn.Server(uvicorn.Config(app, host="127.0.0.1", port=self.port, log_level="critical",
                                                    lifespan="on", timeout_graceful_shutdown=1))
        self.thread = threading.Thread(target=self.server.run, daemon=True)

    def __enter__(self):
        self.thread.start()
        t0 = time.perf_counter()
        while not self.server.started:
            if time.perf_counter() - t0 > 20:
                raise RuntimeError("server did not start")
            time.sleep(0.01)
        return self

    def __exit__(self, *exc):
        self.server.should_exit = True
        self.thread.join(10)


@pytest.fixture(scope="session")
def pg_dsn():
    """A fresh Postgres 17.6 in a container, with the app's schema, for the whole test session."""
    from testcontainers.community.postgres import PostgresContainer
    import asyncpg
    pg = (PostgresContainer(PG_IMAGE, username="app", password="app", dbname="app", driver=None)
          .with_name(f"swe-l4-pg-{os.getpid()}")
          .with_kwargs(mem_limit="1g", nano_cpus=2_000_000_000, cpuset_cpus="8,9"))
    with pg:
        dsn = pg.get_connection_url()

        async def load():
            conn = await asyncpg.connect(dsn)
            await conn.execute((WORLD / "app" / "schema.sql").read_text())
            await conn.close()
        asyncio.run(load())
        yield dsn


@pytest.fixture(scope="session")
def stack(pg_dsn):
    """The stub and the app copy, both served on real sockets. Yields (app base URL, the stub module, the step module)."""
    os.environ.update(TTFT_MS="0", TPOT_MS="1", POOL="4", LAB_KNOBS="1")   # 1 ms a token: the reply really streams
    from model_stub import stub
    with Served(stub.app) as s:
        os.environ.update(DSN=pg_dsn, MODEL_URL=f"http://127.0.0.1:{s.port}")
        mod = importlib.import_module(MODULE)      # Settings() reads the environment at import
        with Served(mod.app) as a:
            yield f"http://127.0.0.1:{a.port}", stub, mod


@pytest.fixture
def stub(stack):
    st = stack[1]
    yield st
    st.MODE.update(mode="normal", fail_rate=1.0, hang_s=600.0, after_tokens=20)


@pytest.fixture
def client(stack):
    import httpx
    with httpx.Client(base_url=stack[0], timeout=20) as c:
        yield c


@pytest.fixture
def db(pg_dsn):
    """Run one query against the test Postgres (to read balances, messages and keys the way an auditor would)."""
    import asyncpg

    def q(sql, *args):
        async def go():
            conn = await asyncpg.connect(pg_dsn)
            try:
                return await conn.fetch(sql, *args)
            finally:
                await conn.close()
        return asyncio.run(go())
    return q
