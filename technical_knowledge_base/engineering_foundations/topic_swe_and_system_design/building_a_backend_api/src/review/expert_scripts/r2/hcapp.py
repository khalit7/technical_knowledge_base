import asyncio, time, os, json
from fastapi import FastAPI
app = FastAPI()
LOG = []
@app.get("/healthz")
async def healthz():
    LOG.append((time.time(), "h", len(asyncio.all_tasks())))
    return {"ok": True}
@app.get("/wait/blocking")
async def wb():
    LOG.append((time.time(), "w", len(asyncio.all_tasks())))
    time.sleep(0.1)
    return {"ok": True}
@app.get("/dump")
async def dump():
    json.dump(LOG, open("hclog.json", "w")); return {"n": len(LOG)}
