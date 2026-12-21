import asyncio, aiohttp, random, time, json
APP="http://127.0.0.1:58291"
async def main():
    rng=random.Random(201); probes=[]
    async with aiohttp.ClientSession(connector=aiohttp.TCPConnector(limit=0), timeout=aiohttp.ClientTimeout(total=180)) as s:
        async def probe():
            end=time.time()+10.5
            while time.time()<end:
                t=time.time()
                async with s.get(APP+"/healthz") as r: await r.read()
                probes.append((t, time.time()))
                await asyncio.sleep(max(0,0.2-(time.time()-t)))
        async def one():
            async with s.get(APP+"/wait/blocking") as r: await r.read()
        pt=asyncio.create_task(probe()); tasks=[]; t0=time.time(); t=t0
        while True:
            t+=rng.expovariate(50)
            if t>t0+10: break
            await asyncio.sleep(max(0,t-time.time())); tasks.append(asyncio.create_task(one()))
        await pt; await asyncio.gather(*tasks)
        async with s.get(APP+"/dump") as r: print(await r.json())
    json.dump(probes, open("probes.json","w"))
asyncio.run(main())
