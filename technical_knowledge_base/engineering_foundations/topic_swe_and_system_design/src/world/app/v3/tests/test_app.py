"""Integration tests: the app against a real Postgres (the core stack's, seeded) and the model stub in-process.
Skipped unless TEST_DSN is set: run_tests.sh starts the core stack, sets it, and stops the stack afterwards."""
import asyncio
import json
import os
import uuid

import pytest

DSN = os.environ.get("TEST_DSN")
pytestmark = pytest.mark.skipif(not DSN, reason="needs TEST_DSN (a seeded Postgres): see run_tests.sh")

if DSN:
    os.environ["DSN"] = DSN
    os.environ["TTFT_MS"], os.environ["TPOT_MS"] = "0", "0"   # the stub without delays
    import asyncpg
    import httpx
    from fastapi.testclient import TestClient

    from chatapp import db
    from chatapp.auth import make_token
    from chatapp.config import Settings
    from chatapp.main import app
    from model_stub import stub

SECRET = "world-secret-not-for-production"


def auth(uid):
    return {"Authorization": "Bearer " + make_token(SECRET, uid)}


@pytest.fixture(scope="module")
def client():
    app.state.model_transport = httpx.ASGITransport(app=stub.app)
    with TestClient(app) as c:
        yield c


@pytest.fixture(autouse=True)
def stub_normal():
    stub.MODE.update(mode="normal", fail_rate=1.0)
    yield
    stub.MODE.update(mode="normal", fail_rate=1.0)


def balance(client, uid):
    return client.get("/v1/me/credits", headers=auth(uid)).json()["balance"]


def test_read_seeded_conversation(client):
    r = client.get("/v1/conversations/1/messages", headers=auth(1))
    assert r.status_code == 200
    msgs = r.json()["messages"]
    assert len(msgs) >= 6 and msgs[0]["role"] == "user"
    assert "db;dur=" in r.headers["server-timing"] and "app;dur=" in r.headers["server-timing"]


def test_other_users_conversation_is_404(client):
    assert client.get("/v1/conversations/1/messages", headers=auth(2)).status_code == 404


def test_no_token_is_401(client):
    assert client.get("/v1/conversations/1/messages").status_code == 401


def test_bad_input_is_422(client):
    assert client.post("/v1/conversations/11/messages", headers=auth(2), json={"content": ""}).status_code == 422


def test_send_whole_reply_spends_one_credit(client):
    before = balance(client, 3)
    r = client.post("/v1/conversations/21/messages", headers=auth(3), json={"content": "hi", "max_tokens": 5, "stream": False})
    assert r.status_code == 200 and r.json()["tokens"] == 5
    assert balance(client, 3) == before - 1
    last = client.get("/v1/conversations/21/messages", headers=auth(3)).json()["messages"][-1]
    assert last["role"] == "assistant" and last["content"] == r.json()["reply"]


def test_streamed_reply_ends_with_timing(client):
    with client.stream("POST", "/v1/conversations/31/messages", headers=auth(4), json={"content": "hi", "max_tokens": 4}) as r:
        body = "".join(r.iter_text())
    tokens = [l for l in body.split("\n\n") if l.startswith("data: ")]
    assert len(tokens) == 4
    done = json.loads(body.split("event: done\ndata: ")[1])
    assert done["tokens"] == 4 and {"app", "db", "model", "model_first_token"} <= set(done["timing"])


def test_idempotency_key_charges_once(client):
    key = str(uuid.uuid4())
    before = balance(client, 5)
    h = {**auth(5), "Idempotency-Key": key}
    a = client.post("/v1/conversations/41/messages", headers=h, json={"content": "once", "max_tokens": 3, "stream": False})
    b = client.post("/v1/conversations/41/messages", headers=h, json={"content": "once", "max_tokens": 3, "stream": False})
    assert a.status_code == b.status_code == 200
    assert b.headers.get("idempotent-replayed") == "true" and a.json() == b.json()
    assert balance(client, 5) == before - 1


def test_model_failure_refunds(client):
    stub.MODE.update(mode="fail")
    before = balance(client, 6)
    r = client.post("/v1/conversations/51/messages", headers=auth(6), json={"content": "x", "stream": False})
    assert r.status_code == 503
    assert balance(client, 6) == before


def test_no_credits_is_402(client):
    u = client.post("/v1/users", json={"name": "broke"}).json()
    c = client.post("/v1/conversations", headers=auth(u["id"]), json={"title": "t"}).json()

    async def drain():
        conn = await asyncpg.connect(DSN)
        await conn.execute("UPDATE credits SET balance = 0 WHERE user_id = $1", u["id"])
        await conn.close()
    asyncio.run(drain())
    r = client.post(f"/v1/conversations/{c['id']}/messages", headers=auth(u["id"]), json={"content": "x", "stream": False})
    assert r.status_code == 402


def test_concurrent_spending_never_overdraws():
    """50 requests at once against a balance of 10: exactly 10 succeed (no lost update)."""
    async def run():
        pool = await asyncpg.create_pool(DSN, min_size=20, max_size=20)
        uid = await pool.fetchval("INSERT INTO users (name) VALUES ('race') RETURNING id")
        await pool.execute("INSERT INTO credits VALUES ($1, 10)", uid)

        async def one():
            async with pool.acquire() as conn:
                return await db.spend_credits(conn, uid, 1)
        got = await asyncio.gather(*[one() for _ in range(50)])
        left = await pool.fetchval("SELECT balance FROM credits WHERE user_id = $1", uid)
        await pool.close()
        return got, left
    got, left = asyncio.run(run())
    assert sum(g is not None for g in got) == 10 and left == 0
