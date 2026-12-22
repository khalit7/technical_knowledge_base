"""Lesson 13's docker runs, on the CPU (no GPU used), one docker lock for all of them:
  python l13_runs.py <scratch folder> flag fallback pasted
Every fault is injected on purpose into containers this script starts; the stacks come down when it ends.
Writes ../runs/l13_<name>.json. Needs the course's world (../../../src/world/README.md)."""
import asyncio
import json
import os
import random
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
os.environ.setdefault("OWNER", "swe-l13")
sys.path[:0] = [HERE, os.path.join(HERE, "../../../src/world/harness")]
import httpx  # noqa: E402
import world as W  # noqa: E402

W.STACK_FILES["l13"] = ["base.yaml", os.path.join(HERE, "l13.yaml")]
RUNS = os.path.join(HERE, "../runs")
STUB = "http://127.0.0.1:58090"
STUB_MODES = ("normal", "fail", "hang", "cut")      # faults of the model stub; the others are faults of the way to it


def save(name, data, lab):
    env = {k: v for k, v in lab.env.items() if k != "stack_env"}
    m = {k: v for k, v in W.machine().items() if k in ("cpu", "logical_cpus", "mem_mib", "docker", "python", "client_cores")}
    json.dump({"name": name, "date": time.strftime("%Y-%m-%d"), "app_hash": W.app_hash(), "gpu": "none used", "machine": m, "stack": env, **data},
              open(os.path.join(RUNS, f"l13_{name}.json"), "w"), indent=1)
    W.log("wrote", name)


def flag(big):
    import l13_flag_run
    with W.Lab("core", services=["pg"], hold_lock=False) as lab:
        save("flag", asyncio.run(l13_flag_run.run(big)), lab)


async def one(c, cid, body, query="", leave=None):
    """One message, as the user sees it: status, ms to the first token (or to the error), and whether the reply finished."""
    t, first, done = time.perf_counter(), None, False
    st = None
    try:
        async with c.stream("POST", f"{W.APP}/v1/conversations/{cid}/messages{query}", headers=W.auth((cid - 1) // 10 + 1), json=body, timeout=leave or 30) as r:
            st = r.status_code
            async for line in r.aiter_lines():
                if first is None and line.startswith("data"):
                    first = (time.perf_counter() - t) * 1000
                done = done or line.startswith("event: done")
    except httpx.HTTPError as e:
        st = st or type(e).__name__
    end = (time.perf_counter() - t) * 1000
    return {"status": st, "first_ms": round(first, 1) if first else None, "end_ms": round(end, 1), "done": done}


async def sends(seconds, rate, seed, query, leave=None):
    rng, tasks = random.Random(seed), []
    cids = rng.sample(range(1, 100_000, 10), 1000)          # one conversation of each of 1,000 users
    async with httpx.AsyncClient(timeout=30, limits=httpx.Limits(max_connections=500)) as c:
        before = await balance(c, cids)
        t0, t, i = time.perf_counter(), 0.0, 0
        while True:
            t += rng.expovariate(rate)
            if t > seconds:
                break
            await asyncio.sleep(max(0, t0 + t - time.perf_counter()))
            tasks.append(asyncio.create_task(one(c, cids[i], {"content": "hello there", "max_tokens": 64}, query, leave)))
            i += 1
        out = await asyncio.gather(*tasks)
        after = await balance(c, cids[:i])
        paid = sum(before[k] - after[k] for k in range(i))
    return out, paid


async def balance(c, cids):
    res = []
    for cid in cids:
        res.append((await c.get(f"{W.APP}/v1/me/credits", headers=W.auth((cid - 1) // 10 + 1))).json()["balance"])
    return res


def fallback(big):
    """20 s of 10 messages a second (64 tokens each), the main provider broken the whole time; 3 repeats, fresh modes."""
    res = {"seconds": 20, "rate": 10, "max_tokens": 64, "deadline_ms": 2000, "cases": {}}
    with W.Lab("l13", env={"L13_LAB": HERE}, hold_lock=False) as lab:
        for rep in range(3):
            for mode in ("normal", "fail", "hang", "cut", "refused", "dns", "drop", "empty"):
                for fb in (False, True):
                    httpx.post(STUB + "/admin/mode", json={"mode": mode if mode in STUB_MODES else "normal"}).raise_for_status()
                    httpx.post(W.APP + "/lab/l13", json={"fallback": fb, "main": "stub" if mode in STUB_MODES else mode}).raise_for_status()
                    began = time.time()
                    out, paid = asyncio.run(sends(20, 10, 100 * rep + 7, "" if fb else "?model_timeout_ms=2000"))
                    lab_state = httpx.get(W.APP + "/lab/l13").json()
                    ok = [x for x in out if x["done"]]
                    codes = {}
                    for x in out:
                        codes[str(x["status"])] = codes.get(str(x["status"]), 0) + 1
                    res["cases"].setdefault(f"{mode}_{'two' if fb else 'one'}", []).append({
                        "sent": len(out), "whole": len(ok), "codes": codes, "started_not_finished": sum(x["status"] == 200 and not x["done"] for x in out),
                        "first_ms": W.summarize([x["first_ms"] for x in out if x["first_ms"]]),
                        "no_reply_ms": W.summarize([x["end_ms"] for x in out if x["status"] != 200]),
                        "waited_over_1s": sum((x["first_ms"] or x["end_ms"]) > 1000 for x in out), "second": lab_state["second"], "credits_paid": paid, "main_calls": len(lab_state["main_calls"]),
                        **({"hang_calls": [[round(a - began, 2), round(b - began, 2), o] for a, b, o in lab_state["main_calls"]]} if mode == "hang" and fb else {})})
                    W.log(mode, fb, {k: v for k, v in res["cases"][f"{mode}_{'two' if fb else 'one'}"][-1].items() if "ms" not in k})
        res["leave"] = leave()
        save("fallback", res, lab)


def leave():
    """The main provider hangs for 12 s and every user gives up after 1 s; then it works again. Does the app go back to it?"""
    httpx.post(STUB + "/admin/mode", json={"mode": "hang"}).raise_for_status()
    httpx.post(W.APP + "/lab/l13", json={"fallback": True}).raise_for_status()
    out, _ = asyncio.run(sends(12, 10, 5, "", leave=1.0))
    before = httpx.get(W.APP + "/lab/l13").json()["main_calls"]
    httpx.post(STUB + "/admin/mode", json={"mode": "normal"}).raise_for_status()
    time.sleep(5)
    back, _ = asyncio.run(sends(3, 10, 6, ""))
    after = httpx.get(W.APP + "/lab/l13").json()["main_calls"][len(before):]
    return {"left": sum(x["status"] == "ReadTimeout" for x in out), "sent": len(out), "calls_while_hanging": len(before),
            "ends": {k: sum(x[2] == k for x in before) for k in {x[2] for x in before}},
            "sent_after": len(back), "whole_after": sum(x["done"] for x in back), "main_ok_after": sum(x[2] == "ok" for x in after)}


def pasted(big):
    """Two users, 12 messages each in a new conversation: one types a line, the other pastes 6,000 characters each time.
    What the app sends the model each time (its last 10 messages), in characters."""
    res = {"messages": 12, "history": 10, "max_tokens": 256}

    async def go(text):
        async with httpx.AsyncClient(timeout=30) as c:
            u = (await c.post(W.APP + "/v1/users", json={"name": "synthetic"})).json()
            h = {"authorization": f"Bearer {u['token']}"}
            cid = (await c.post(W.APP + "/v1/conversations", json={}, headers=h)).json()["id"]
            for _ in range(12):
                r = await c.post(f"{W.APP}/v1/conversations/{cid}/messages", json={"content": text, "stream": False}, headers=h)
                r.raise_for_status()
            return u["credits"] - (await c.get(W.APP + "/v1/me/credits", headers=h)).json()["balance"]

    with W.Lab("l13", env={"L13_LAB": HERE}, hold_lock=False) as lab:
        for name, text in (("line", "can you make the second part shorter please"), ("paste", "lorem ipsum " * 500)):
            httpx.post(W.APP + "/lab/l13", json={"fallback": False}).raise_for_status()
            credits = asyncio.run(go(text))
            res[name] = {"message_chars": len(text), "credits": credits, "prompt_chars": httpx.get(W.APP + "/lab/l13").json()["prompt_chars"]}
        save("pasted", res, lab)


if __name__ == "__main__":
    big, names = sys.argv[1], sys.argv[2:]
    os.makedirs(RUNS, exist_ok=True)
    W.lock("acquire", wait=6 * 3600)
    try:
        W.pin_client()
        for n in names:
            {"flag": flag, "fallback": fallback, "pasted": pasted}[n](big)
    finally:
        W.lock("release")
