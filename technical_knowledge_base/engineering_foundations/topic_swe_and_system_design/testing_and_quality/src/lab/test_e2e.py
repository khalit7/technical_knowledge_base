"""End-to-end tests: the app as it runs in production, from outside, over HTTP. The world's core stack must be up
(the app, Postgres with the seeded world and the model stub, each in its own container: sh stacks/stack.sh up core);
L3_BASE and L3_STUB give their addresses. Each test is one thing a user does."""
import json
import os
import time

import httpx
import pytest

BASE = os.environ.get("L3_BASE", "http://127.0.0.1:58080")
STUB = os.environ.get("L3_STUB", "http://127.0.0.1:58090")


@pytest.fixture
def c():
    with httpx.Client(base_url=BASE, timeout=30) as client:
        yield client
    httpx.post(STUB + "/admin/mode", json={"mode": "normal", "after_tokens": 20})


@pytest.fixture
def user(c):
    u = c.post("/v1/users", json={"name": "e2e"}).json()
    h = {"Authorization": "Bearer " + u["token"]}
    cid = c.post("/v1/conversations", headers=h, json={"title": "e2e"}).json()["id"]
    return h, cid


def credits(c, h):
    return c.get("/v1/me/credits", headers=h).json()["balance"]


def stream_message(c, h, cid, content, max_tokens):
    tokens, done = [], None
    with c.stream("POST", f"/v1/conversations/{cid}/messages", headers=h,
                  json={"content": content, "max_tokens": max_tokens}) as r:
        assert r.status_code == 200
        event = None
        for line in r.iter_lines():
            if line.startswith("event: "):
                event = line[7:]
            elif line.startswith("data: "):
                data = json.loads(line[6:])
                if event == "done":
                    done = data
                else:
                    tokens.append(data["token"])
    return tokens, done


def test_a_new_user_sends_a_message_and_reads_the_reply(c, user):
    h, cid = user
    assert credits(c, h) == 100
    tokens, done = stream_message(c, h, cid, "hello", max_tokens=8)
    assert len(tokens) == 8 and done["tokens"] == 8
    msgs = c.get(f"/v1/conversations/{cid}/messages", headers=h).json()["messages"]
    assert [m["role"] for m in msgs] == ["user", "assistant"]
    assert msgs[1]["content"] == "".join(tokens)
    assert credits(c, h) == 99


def test_a_strange_token_is_refused_not_a_crash(c):
    """Found by the property test (section 4): a token whose id is a superscript digit."""
    r = c.get("/v1/conversations/1/messages", headers={"Authorization": "Bearer ²".encode("latin-1")})   # the byte 0xB2 on the wire
    assert r.status_code == 401


def test_a_reply_cut_mid_stream_is_refunded_or_stored(c, user):
    """The model stub drops the connection after 5 tokens have reached the user."""
    h, cid = user
    httpx.post(STUB + "/admin/mode", json={"mode": "cut", "after_tokens": 5})
    got, ending = [], "the stream ended normally"
    try:
        with c.stream("POST", f"/v1/conversations/{cid}/messages", headers=h, json={"content": "hi", "max_tokens": 50}) as r:
            for line in r.iter_lines():
                if line.startswith("data: "):
                    got.append(line)
    except httpx.HTTPError as e:
        ending = f"the stream broke ({type(e).__name__})"
    msgs = c.get(f"/v1/conversations/{cid}/messages", headers=h).json()["messages"]
    stored = msgs[-1]["role"] == "assistant"
    refunded = credits(c, h) == 100
    assert stored or refunded, f"user got {len(got)} tokens, then {ending}; charged {100 - credits(c, h)} credit; reply stored: {stored}"
