import asyncio,aiohttp,sys,time,random
hp=sys.argv[1]; host,port=(hp.split(':') if ':' in hp else ('127.0.0.1',hp)); path=sys.argv[2]; R=float(sys.argv[3]); D=float(sys.argv[4])
async def one(s,due,res,t0):
    await asyncio.sleep(max(0,due-(time.perf_counter()-t0)))
    try:
        async with s.get(f'http://{host}:{port}{path}',timeout=aiohttp.ClientTimeout(total=120)) as r: await r.read(); ok=r.status==200
    except Exception as e: ok=False
    res.append((due,time.perf_counter()-t0,ok))
async def main():
    random.seed(1); t=0; dues=[]
    while True:
        t+=random.expovariate(R)
        if t>D: break
        dues.append(t)
    res=[]
    async with aiohttp.ClientSession(connector=aiohttp.TCPConnector(limit=0)) as s:
        t0=time.perf_counter()
        await asyncio.gather(*[one(s,d,res,t0) for d in dues])
    ok=[r for r in res if r[2]]; last=max(r[1] for r in res); lat=sorted((r[1]-r[0])*1000 for r in ok)
    print(f'{path}@{R:.0f} sent {len(dues)} ok {len(ok)} span {last:.1f}s finished/s {len(ok)/last:.0f} p50 {lat[len(lat)//2]:.0f}ms p99 {lat[int(len(lat)*.99)]:.0f}ms')
asyncio.run(main())
