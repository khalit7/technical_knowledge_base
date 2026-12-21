"""Tests of the app's model call, with the model replaced by the model stub running in the same process (a fake the
test controls: it can fail, hang or cut a reply on command). Postgres is real (testcontainers, conftest.py).
Each test asks one question a user would: was I charged, and did I get an answer in time?"""
import json
import os
import time

import httpx
import pytest

SECRET = "world-secret-not-for-production"


@pytest.fixture(scope="module")
def app_client(pg_dsn):
    os.environ.update(DSN=pg_dsn, TTFT_MS="0", TPOT_MS="0")     # read when the app and the stub are imported
    from fastapi.testclient import TestClient
    from chatapp.main import app
    from model_stub import stub
    app.state.model_transport = httpx.ASGITransport(app=stub.app)   # the seam: the app's HTTP client talks to the stub
    with TestClient(app, raise_server_exceptions=False) as c:
        c.stub = stub
        yield c


@pytest.fixture
def user(app_client):
    """A new user with 100 credits and one conversation; the stub back to normal afterwards."""
    u = app_client.post("/v1/users", json={"name": "test"}).json()
    h = {"Authorization": "Bearer " + u["token"]}
    cid = app_client.post("/v1/conversations", headers=h, json={"title": "t"}).json()["id"]
    yield h, cid
    app_client.stub.MODE.update(mode="normal", fail_rate=1.0, hang_s=600.0, after_tokens=20)


def balance(c, h):
    return c.get("/v1/me/credits", headers=h).json()["balance"]


def test_a_reply_costs_one_credit_and_is_stored(app_client, user, record_property):
    h, cid = user
    t0 = time.perf_counter()
    r = app_client.post(f"/v1/conversations/{cid}/messages", headers=h, json={"content": "hi", "max_tokens": 5, "stream": False})
    record_property("took_s", round(time.perf_counter() - t0, 4)); record_property("status", r.status_code)
    record_property("balance", balance(app_client, h))
    assert r.status_code == 200 and r.json()["tokens"] == 5
    assert balance(app_client, h) == 99
    stored = app_client.get(f"/v1/conversations/{cid}/messages", headers=h).json()["messages"][-1]
    assert stored["role"] == "assistant" and stored["content"] == r.json()["reply"]


def test_model_error_answers_503_and_refunds(app_client, user, record_property):
    h, cid = user
    app_client.stub.MODE.update(mode="fail")
    t0 = time.perf_counter()
    r = app_client.post(f"/v1/conversations/{cid}/messages", headers=h, json={"content": "hi", "stream": False})
    record_property("took_s", round(time.perf_counter() - t0, 4)); record_property("status", r.status_code)
    record_property("balance", balance(app_client, h))
    assert r.status_code == 503
    assert balance(app_client, h) == 100


def test_model_hang_is_cut_off_by_the_deadline_and_refunds(app_client, user, record_property):
    h, cid = user
    app_client.stub.MODE.update(mode="hang")
    t0 = time.perf_counter()
    r = app_client.post(f"/v1/conversations/{cid}/messages?model_timeout_ms=300", headers=h,
                        json={"content": "hi", "stream": False})
    took = time.perf_counter() - t0
    record_property("took_s", round(took, 4)); record_property("status", r.status_code); record_property("balance", balance(app_client, h))
    assert r.status_code == 503 and took < 1.0
    assert balance(app_client, h) == 100


@pytest.mark.xfail(strict=True, reason="the app has no default model deadline yet (lesson 11 adds one)")
def test_model_hang_without_a_deadline_still_answers_within_a_second(app_client, user, record_property):
    """The app's default: no deadline on the model (lesson 11 adds one). The stub hangs for 3 s here."""
    h, cid = user
    app_client.stub.MODE.update(mode="hang", hang_s=3.0)
    t0 = time.perf_counter()
    r = app_client.post(f"/v1/conversations/{cid}/messages", headers=h, json={"content": "hi", "max_tokens": 3, "stream": False})
    took = time.perf_counter() - t0
    last = app_client.get(f"/v1/conversations/{cid}/messages", headers=h).json()["messages"][-1]
    stored = last["role"] == "assistant"
    record_property("reply_chars", len(last["content"]) if stored else -1)     # the stub ends a hang without a token
    record_property("took_s", round(took, 4)); record_property("status", r.status_code)
    record_property("balance", balance(app_client, h)); record_property("stored", stored)
    assert took < 1.0, f"the user waited {took:.2f} s"


def test_a_cut_reply_is_refunded_or_stored(app_client, user, record_property):
    """The stub drops the stream after 5 tokens. A user who got 5 tokens of a broken reply: was it stored, or refunded?
    In this process the stub's reply is not really streamed (httpx's ASGI transport collects the whole body before the
    app sees any of it), so the cut reaches the app before its first token and the app refunds; over a real network
    (test_e2e.py) the first tokens reach the user first."""
    h, cid = user
    app_client.stub.MODE.update(mode="cut", after_tokens=5)
    t0 = time.perf_counter()
    with app_client.stream("POST", f"/v1/conversations/{cid}/messages", headers=h, json={"content": "hi", "max_tokens": 50}) as r:
        status = r.status_code
        try:
            body = "".join(r.iter_text())
        except Exception as e:      # the stream ends abruptly
            body = f"<stream broke: {type(e).__name__}>"
    msgs = app_client.get(f"/v1/conversations/{cid}/messages", headers=h).json()["messages"]
    stored = msgs[-1]["role"] == "assistant"
    refunded = balance(app_client, h) == 100
    record_property("took_s", round(time.perf_counter() - t0, 4)); record_property("status", status)
    record_property("balance", balance(app_client, h)); record_property("stored", stored)
    assert stored or refunded, f"charged {100 - balance(app_client, h)} credit, reply stored: {stored}; body ends {body[-80:]!r}"
