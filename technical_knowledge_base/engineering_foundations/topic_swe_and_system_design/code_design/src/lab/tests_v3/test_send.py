"""Characterization tests of the app's send handler (POST /v1/conversations/{id}/messages), written before the
refactor (test 4 updated at step 8, in its own commit): each records what the handler does TODAY, good or bad, so that any change of behaviour turns a test red.
Tests 11 to 14 now state the behaviour the four bugs should have had (the fixes, test first).
Run over real sockets (conftest.py): the stub and the app copy (STEP) in threads, Postgres in a container."""
import json
import uuid

import pytest


def new_user(client, credits=None, db=None):
    """A new user (100 credits) with one conversation: (user id, Authorization header, conversation id)."""
    u = client.post("/v1/users", json={"name": "t"}).json()
    h = {"Authorization": "Bearer " + u["token"]}
    cid = client.post("/v1/conversations", headers=h, json={"title": "t"}).json()["id"]
    if credits is not None:
        db("UPDATE credits SET balance = $2 WHERE user_id = $1", u["id"], credits)
    return u["id"], h, cid


def balance(db, uid):
    return db("SELECT balance FROM credits WHERE user_id = $1", uid)[0]["balance"]


def stored(db, cid):
    return [(r["role"], r["content"]) for r in db("SELECT role, content FROM messages WHERE conversation_id = $1 ORDER BY id", cid)]


def stream(client, path, headers, body):
    """Send a message and read the streamed reply: (status, tokens received, how the stream ended, raw text)."""
    with client.stream("POST", path, headers=headers, json=body) as r:
        text, end = [], "complete"
        try:
            for t in r.iter_text():
                text.append(t)
        except Exception as e:          # the connection broke mid-reply
            end = type(e).__name__
        raw = "".join(text)
        return r.status_code, raw.count('data: {"token"'), end, raw


# 1 to 5: the checks before any credit is spent
def test_01_no_token_is_401(client):
    r = client.post("/v1/conversations/1/messages", json={"content": "hi"})
    assert r.status_code == 401


def test_02_not_your_conversation_is_404_and_costs_nothing(client, db):
    uid, h, cid = new_user(client)
    _, other, _ = new_user(client)
    assert client.post(f"/v1/conversations/{cid}/messages", headers=other, json={"content": "hi"}).status_code == 404
    assert client.post("/v1/conversations/999999/messages", headers=h, json={"content": "hi"}).status_code == 404
    assert balance(db, uid) == 100 and stored(db, cid) == []


def test_03_empty_content_is_422(client):
    _, h, cid = new_user(client)
    assert client.post(f"/v1/conversations/{cid}/messages", headers=h, json={"content": ""}).status_code == 422


def test_04_no_token_and_empty_content_is_401(client):
    """Two things wrong at once: which answer wins? Decided at step 8: who is calling comes first (401), so a caller
    without a valid token learns nothing about what the endpoint expects."""
    r = client.post("/v1/conversations/1/messages", json={"content": ""})
    assert r.status_code == 401


def test_05_no_credits_is_402_and_nothing_stored(client, db):
    uid, h, cid = new_user(client, credits=0, db=db)
    r = client.post(f"/v1/conversations/{cid}/messages", headers=h, json={"content": "hi", "stream": False})
    assert r.status_code == 402 and balance(db, uid) == 0 and stored(db, cid) == []


# 6 to 10: the paths that work
def test_06_whole_reply_costs_one_credit_and_is_stored(client, db):
    uid, h, cid = new_user(client)
    r = client.post(f"/v1/conversations/{cid}/messages", headers=h, json={"content": "hi", "max_tokens": 5, "stream": False})
    assert r.status_code == 200 and r.json()["tokens"] == 5
    assert "model_first_token;dur=" in r.headers["server-timing"]
    assert balance(db, uid) == 99 and stored(db, cid) == [("user", "hi"), ("assistant", r.json()["reply"])]


def test_07_streamed_reply_sends_tokens_then_done(client, db):
    uid, h, cid = new_user(client)
    status, ntok, end, raw = stream(client, f"/v1/conversations/{cid}/messages", h, {"content": "hi", "max_tokens": 5})
    done = json.loads(raw.split("event: done\ndata: ")[1])
    assert status == 200 and ntok == 5 and end == "complete" and done["tokens"] == 5
    assert {"app", "db", "model", "model_first_token", "total"} <= set(done["timing"])
    assert balance(db, uid) == 99 and len(stored(db, cid)) == 2


def test_08_idempotency_key_replays_and_charges_once(client, db):
    uid, h, cid = new_user(client)
    hk = {**h, "Idempotency-Key": str(uuid.uuid4())}
    body = {"content": "once", "max_tokens": 3, "stream": False}
    a, b = client.post(f"/v1/conversations/{cid}/messages", headers=hk, json=body), client.post(f"/v1/conversations/{cid}/messages", headers=hk, json=body)
    assert a.status_code == b.status_code == 200 and a.json() == b.json()
    assert b.headers.get("idempotent-replayed") == "true" and "idempotent-replayed" not in a.headers
    assert balance(db, uid) == 99 and len(stored(db, cid)) == 2


def test_09_model_error_is_503_refunded_and_key_released(client, db, stub):
    uid, h, cid = new_user(client)
    hk = {**h, "Idempotency-Key": str(uuid.uuid4())}
    stub.MODE.update(mode="fail")
    r = client.post(f"/v1/conversations/{cid}/messages", headers=hk, json={"content": "hi", "stream": False})
    assert r.status_code == 503 and r.json()["error"] == "model unavailable: ModelError"
    assert balance(db, uid) == 100 and stored(db, cid) == [("user", "hi")]
    stub.MODE.update(mode="normal")
    assert client.post(f"/v1/conversations/{cid}/messages", headers=hk, json={"content": "hi", "max_tokens": 2, "stream": False}).status_code == 200


def test_10_a_model_deadline_answers_503_and_refunds(client, db, stub):
    uid, h, cid = new_user(client)
    stub.MODE.update(mode="hang", hang_s=2.0)
    r = client.post(f"/v1/conversations/{cid}/messages?model_timeout_ms=100", headers=h, json={"content": "hi", "stream": False})
    assert r.status_code == 503 and balance(db, uid) == 100


# 11 to 14: what the four bugs should do instead (written first, red on the unfixed handler; the refactor's step 10 makes
# each fix one place): a reply that does not finish costs nothing, and an empty reply is a failure.
def test_11_cut_streamed_reply_is_refunded_and_the_key_released(client, db, stub):
    uid, h, cid = new_user(client)
    hk = {**h, "Idempotency-Key": str(uuid.uuid4())}
    stub.MODE.update(mode="cut", after_tokens=5)
    status, ntok, end, raw = stream(client, f"/v1/conversations/{cid}/messages", hk, {"content": "hi", "max_tokens": 50})
    assert (status, ntok, end) == (200, 5, "complete") and "event: error" in raw   # 5 tokens, then an error event
    assert balance(db, uid) == 100 and stored(db, cid) == [("user", "hi")]          # refunded, no reply stored
    stub.MODE.update(mode="normal")
    retry = client.post(f"/v1/conversations/{cid}/messages", headers=hk, json={"content": "hi", "max_tokens": 2, "stream": False})
    assert retry.status_code == 200                                                  # the key was released


def test_12_cut_whole_reply_is_503_and_refunded(client, db, stub):
    uid, h, cid = new_user(client)
    stub.MODE.update(mode="cut", after_tokens=5)
    r = client.post(f"/v1/conversations/{cid}/messages", headers=h, json={"content": "hi", "max_tokens": 50, "stream": False})
    assert r.status_code == 503 and balance(db, uid) == 100 and stored(db, cid) == [("user", "hi")]


def test_13_cut_before_the_first_token_is_503_and_refunded(client, db, stub):
    uid, h, cid = new_user(client)
    stub.MODE.update(mode="cut", after_tokens=0)
    status, ntok, _, _ = stream(client, f"/v1/conversations/{cid}/messages", h, {"content": "hi", "max_tokens": 50})
    assert (status, ntok) == (503, 0) and balance(db, uid) == 100 and stored(db, cid) == [("user", "hi")]


def test_14_stalled_model_with_no_token_is_503_and_refunded(client, db, stub):
    uid, h, cid = new_user(client)
    stub.MODE.update(mode="hang", hang_s=0.3)                               # the model stalls, then ends with no token
    r = client.post(f"/v1/conversations/{cid}/messages", headers=h, json={"content": "hi", "stream": False})
    assert r.status_code == 503 and balance(db, uid) == 100 and stored(db, cid) == [("user", "hi")]
