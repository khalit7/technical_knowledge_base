"""Probe (not a test suite): what does the send handler do today in each situation? Prints one line per situation.
Run as: STEP=0 pytest -q -s probe_behaviour.py"""
import json
import uuid

SECRET = "world-secret-not-for-production"


def new_user(client):
    u = client.post("/v1/users", json={"name": "t"}).json()
    h = {"Authorization": "Bearer " + u["token"]}
    cid = client.post("/v1/conversations", headers=h, json={"title": "t"}).json()["id"]
    return u["id"], h, cid


def state(db, uid, cid, key=None):
    bal = db("SELECT balance FROM credits WHERE user_id=$1", uid)[0]["balance"]
    msgs = [(r["role"], r["content"]) for r in db("SELECT role, content FROM messages WHERE conversation_id=$1 ORDER BY id", cid)]
    k = db("SELECT response IS NULL AS open FROM idempotency_keys WHERE user_id=$1 AND key=$2", uid, key) if key else []
    return {"balance": bal, "msgs": [(r, c[:20]) for r, c in msgs], "key": (k[0]["open"] and "claimed, no response" or "has response") if k else None}


def send(client, h, cid, body, key=None, q=""):
    hh = dict(h, **({"Idempotency-Key": key} if key else {}))
    try:
        with client.stream("POST", f"/v1/conversations/{cid}/messages{q}", headers=hh, json=body) as r:
            chunks = []
            try:
                for t in r.iter_text():
                    chunks.append(t)
                end = "complete"
            except Exception as e:
                end = f"broke: {type(e).__name__}"
            body_text = "".join(chunks)
            return r.status_code, end, body_text.count("data: {\"token\""), body_text[-120:]
    except Exception as e:
        return None, f"request failed: {type(e).__name__}", 0, ""


def test_probe(client, stub, db):
    rows = []
    for name, mode, body, key, q in [
        ("normal stream", {}, {"content": "hi", "max_tokens": 5}, None, ""),
        ("normal whole", {}, {"content": "hi", "max_tokens": 5, "stream": False}, None, ""),
        ("cut after 5 stream", {"mode": "cut", "after_tokens": 5}, {"content": "hi", "max_tokens": 50}, None, ""),
        ("cut after 5 stream, key", {"mode": "cut", "after_tokens": 5}, {"content": "hi", "max_tokens": 50}, "K", ""),
        ("cut after 5 whole", {"mode": "cut", "after_tokens": 5}, {"content": "hi", "max_tokens": 50, "stream": False}, None, ""),
        ("cut after 0 stream", {"mode": "cut", "after_tokens": 0}, {"content": "hi", "max_tokens": 50}, None, ""),
        ("fail stream", {"mode": "fail"}, {"content": "hi"}, "K", ""),
        ("hang 0.3 stream", {"mode": "hang", "hang_s": 0.3}, {"content": "hi"}, None, ""),
        ("hang 0.3 whole", {"mode": "hang", "hang_s": 0.3}, {"content": "hi", "stream": False}, None, ""),
        ("hang deadline 100ms", {"mode": "hang", "hang_s": 2}, {"content": "hi", "stream": False}, None, "?model_timeout_ms=100"),
    ]:
        stub.MODE.update(mode="normal", fail_rate=1.0, hang_s=600.0, after_tokens=20)
        stub.MODE.update(mode)
        uid, h, cid = new_user(client)
        k = (key + str(uuid.uuid4())) if key else None
        res = send(client, h, cid, body, k, q)
        st = state(db, uid, cid, k)
        line = {"case": name, "status": res[0], "end": res[1], "tokens": res[2], **st}
        if k:
            stub.MODE.update(mode="normal")
            res2 = send(client, h, cid, {"content": "hi", "max_tokens": 3, "stream": False}, k)
            line["retry_same_key"] = res2[0]
        print(json.dumps(line))
    # status orders
    print("no token, empty content:", client.post("/v1/conversations/1/messages", json={"content": ""}).status_code)
    print("no token:", client.post("/v1/conversations/1/messages", json={"content": "x"}).status_code)
