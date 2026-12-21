import aiohttp, time
from conc_app import app, BODY, STUB, out
app.router.routes = [r for r in app.router.routes if getattr(r,'path','')!='/call/async']
S={}
@app.get("/call/async")
async def call_async():
    if 'c' not in S: S['c']=aiohttp.ClientSession(connector=aiohttp.TCPConnector(limit=0))
    t0=time.time()
    async with S['c'].post(STUB+"/v1/chat/completions", json=BODY) as r:
        r.raise_for_status(); await r.read()
    return out(t0,"call_async_aio")
