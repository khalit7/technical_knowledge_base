"""A behaviour the 14 characterization tests do not cover: with OUTBOX=1 (lesson 8's outbox), every stored user message
also writes one outbox event in the same transaction. Run with OUTBOX=1 in the environment (run_steps.py sets it)."""
import os

from tests_v1.test_send import new_user


def test_outbox_event_written_for_each_message(client, db):
    assert os.environ.get("OUTBOX") == "1"
    _, h, cid = new_user(client)
    r = client.post(f"/v1/conversations/{cid}/messages", headers=h, json={"content": "hi", "max_tokens": 2, "stream": False})
    assert r.status_code == 200
    rows = db("SELECT payload FROM outbox WHERE (payload->>'conversation_id')::bigint = $1", cid)
    assert len(rows) == 1
