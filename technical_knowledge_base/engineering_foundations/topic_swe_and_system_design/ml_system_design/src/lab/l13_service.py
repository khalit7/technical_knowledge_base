"""The flag service: one small FastAPI program beside the app, reading the app's Postgres. The app calls it once in a
conversation, when the user has been silent for ten minutes. Started by l13_flag_run.py as: MODEL=model.pkl uvicorn l13_service:app --port 58095
COUNT=rows starts the wrong version (section 2), which counts the replies too."""
import os
import pickle
from contextlib import asynccontextmanager

import asyncpg
from fastapi import FastAPI

COUNT = {"user": "count(*) FILTER (WHERE role = 'user')", "rows": "count(*)"}[os.environ.get("COUNT", "user")]
LIVE_SQL = rf"""
SELECT {COUNT} AS user_msgs,
       (array_agg(content ORDER BY id DESC) FILTER (WHERE role = 'user'))[1] ~* '\m(still|again)\M' AS says_still,
       bool_or(role = 'user' AND content ~* '\m(person|human)\M') AS asks_person,
       bool_or(role = 'user' AND content ~* '\mcharged\M') AS charge
FROM messages WHERE conversation_id = $1"""
S = {}


@asynccontextmanager
async def lifespan(app):
    S["models"] = pickle.load(open(os.environ["MODEL"], "rb"))       # {"a": ..., "b": ...}, written by l13_flag_run.py
    S["pool"] = await asyncpg.create_pool(os.environ["DSN"], min_size=4, max_size=4)
    yield
    await S["pool"].close()


app = FastAPI(lifespan=lifespan)


@app.post("/flag/{conversation_id}")
async def flag(conversation_id: int):
    x = [float(v) for v in await S["pool"].fetchrow(LIVE_SQL, conversation_id)]
    p = S["models"]["a"].predict_proba([x])[0, 1]                    # the chance that a human is needed
    shadow = S["models"]["b"].predict_proba([x])[0, 1]               # the candidate: logged, never acted on
    return {"flag": bool(p > 0.2), "chance": float(p), "shadow_flag": bool(shadow > 0.2), "features": x}
