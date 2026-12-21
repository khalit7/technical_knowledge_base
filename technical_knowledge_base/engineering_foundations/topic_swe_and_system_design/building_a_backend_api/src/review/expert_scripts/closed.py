import asyncio,aiohttp,sys,time,statistics,collections
port=int(sys.argv[1]); U=32; D=10
async def user(s,res,stop,pids):
    while time.perf_counter()<stop:
        t=time.perf_counter()
        async with s.get(f'http://127.0.0.1:{port}/cpu/async') as r: j=await r.json()
        res.append((time.perf_counter()-t)*1000); pids[j['pid']]+=1
async def main():
    async with aiohttp.ClientSession(connector=aiohttp.TCPConnector(limit=0)) as s:
        w=[];pw=collections.Counter(); st=time.perf_counter()+2
        await asyncio.gather(*[user(s,w,st,pw) for _ in range(U)])
        res=[];pids=collections.Counter(); t0=time.perf_counter(); stop=t0+D
        await asyncio.gather(*[user(s,res,stop,pids) for _ in range(U)])
        el=time.perf_counter()-t0
        res.sort(); print(port,'rps %.0f p50 %.1f p99 %.1f'%(len(res)/el,res[len(res)//2],res[int(len(res)*.99)]),sorted(pids.values(),reverse=True))
asyncio.run(main())
