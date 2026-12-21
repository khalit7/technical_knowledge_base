"""The two bug fixes, applied to the handler before the refactor (step 0) and after it (step 10), by exact text edits,
so the two diffs can be compared. Fix A: a reply that does not finish costs nothing (refund, key released, 503 or an
error event). Fix B: a model that ends with no token is a failure, not an empty reply. Writes fixes/<step>_<fix>.py."""
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
STEPS, OUT = HERE / "steps", HERE / "fixes"


def edit(text, old, new, what):
    n = text.count(old)
    if n != 1:
        sys.exit(f"{what}: edit matched {n} times:\n{old[:300]}")
    return text.replace(old, new)


IMPORT = [("import asyncpg\n", "import asyncpg\nimport httpx\n")]

A0 = IMPORT + [
    ("""                                              retry_on=(ModelError, OSError, asyncio.TimeoutError, ConnectionError))
    except (ModelError, OSError, asyncio.TimeoutError, ConnectionError, R.BreakerOpen) as e:""",
     """                                              retry_on=(ModelError, OSError, asyncio.TimeoutError, ConnectionError, httpx.TransportError))
    except (ModelError, OSError, asyncio.TimeoutError, ConnectionError, httpx.TransportError, R.BreakerOpen) as e:"""),
    ("""    if not body.stream:
        pieces = [first] + [p async for p in rest]
""",
     """    if not body.stream:
        try:
            pieces = [first] + [p async for p in rest]
        except (ModelError, OSError, asyncio.TimeoutError, ConnectionError, httpx.TransportError) as e:
            M.MODEL_CALLS.labels("failed").inc()
            timer.parts["model"] += (time.perf_counter() - t_model) * 1000
            with timer.part("db"):
                async with pool.acquire() as conn, conn.transaction():
                    await db.refund_credits(conn, uid, S.cost_per_message)
                    if idempotency_key:
                        await conn.execute("DELETE FROM idempotency_keys WHERE user_id = $1 AND key = $2", uid, idempotency_key)
            finish("send", 503, timer)
            return JSONResponse({"error": f"model unavailable: {type(e).__name__}"}, 503, headers={"Server-Timing": timer.header()})
"""),
    ("""        async for p in rest:
            pieces.append(p)
            yield "data: " + json.dumps({"token": p}) + "\\n\\n"
""",
     """        try:
            async for p in rest:
                pieces.append(p)
                yield "data: " + json.dumps({"token": p}) + "\\n\\n"
        except (ModelError, OSError, asyncio.TimeoutError, ConnectionError, httpx.TransportError) as e:
            M.MODEL_CALLS.labels("failed").inc()
            timer.parts["model"] += (time.perf_counter() - t_model) * 1000
            with timer.part("db"):
                async with pool.acquire() as conn, conn.transaction():
                    await db.refund_credits(conn, uid, S.cost_per_message)
                    if idempotency_key:
                        await conn.execute("DELETE FROM idempotency_keys WHERE user_id = $1 AND key = $2", uid, idempotency_key)
            finish("send", 503, timer)
            yield "event: error\\ndata: " + json.dumps({"error": f"model unavailable: {type(e).__name__}"}) + "\\n\\n"
            return
"""),
]
B0 = [("""                                              retry_on=(ModelError, OSError, asyncio.TimeoutError, ConnectionError, httpx.TransportError))
""",
       """                                              retry_on=(ModelError, OSError, asyncio.TimeoutError, ConnectionError, httpx.TransportError))
        if not first:                                       # the model ended without a single token
            raise ModelError("the model sent no token")
""")]

A10 = IMPORT + [
    ("MODEL_ERRORS = (ModelError, OSError, asyncio.TimeoutError, ConnectionError)",
     "MODEL_ERRORS = (ModelError, OSError, asyncio.TimeoutError, ConnectionError, httpx.TransportError)"),
    ("""                                                       retry_on=MODEL_ERRORS)
        except (*MODEL_ERRORS, R.BreakerOpen) as e:
            M.MODEL_CALLS.labels("failed").inc()
            self.timer.parts["model"] += (time.perf_counter() - t_model) * 1000
            await self.cancel()
            yield Event("error", {"error": f"model unavailable: {type(e).__name__}"})
            return
        pieces = [first]
        yield Event("token", {"token": first})
        async for p in rest:
            pieces.append(p)
            yield Event("token", {"token": p})
""",
     """                                                       retry_on=MODEL_ERRORS)
            pieces = [first]
            yield Event("token", {"token": first})
            async for p in rest:
                pieces.append(p)
                yield Event("token", {"token": p})
        except (*MODEL_ERRORS, R.BreakerOpen) as e:
            M.MODEL_CALLS.labels("failed").inc()
            self.timer.parts["model"] += (time.perf_counter() - t_model) * 1000
            await self.cancel()
            yield Event("error", {"error": f"model unavailable: {type(e).__name__}"})
            return
"""),
]
B10 = [("""                                                       retry_on=MODEL_ERRORS)
            pieces = [first]
""",
        """                                                       retry_on=MODEL_ERRORS)
            if not first:                                   # the model ended without a single token
                raise ModelError("the model sent no token")
            pieces = [first]
""")]

if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    (OUT / "__init__.py").write_text("")
    for step, a, b in (("step0", A0, B0), ("step10", A10, B10)):
        t = (STEPS / f"{step}.py").read_text()
        for o, n in a:
            t = edit(t, o, n, f"{step} fix A")
        (OUT / f"{step}_fixA.py").write_text(t)
        for o, n in b:
            t = edit(t, o, n, f"{step} fix B")
        (OUT / f"{step}_fixAB.py").write_text(t)
    print("wrote", sorted(p.name for p in OUT.glob("step*.py")))
