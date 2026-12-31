# the pool's first job forks the server while a connection is open: does the client still see the end when the server closes?
import asyncio, concurrent.futures, sys, multiprocessing, time
def work(): return 1
async def main(method, early):
    pool=concurrent.futures.ProcessPoolExecutor(1,mp_context=multiprocessing.get_context(method)); loop=asyncio.get_running_loop()
    if early: await loop.run_in_executor(pool,work)
    async def serve(r,w):
        await r.readline(); await loop.run_in_executor(pool,work); w.write(b'done\n'); await w.drain(); w.close()
    s=await asyncio.start_server(serve,'127.0.0.1',0); r,w=await asyncio.open_connection(*s.sockets[0].getsockname()); w.write(b'x\n')
    print(method,'pool used before the first connection' if early else 'pool first used inside a handler','| answer',await r.readline(),end=' ')
    try: print('end seen:',await asyncio.wait_for(r.read(),2))
    except asyncio.TimeoutError: print('NO END after 2 s')
    pool.shutdown()
if __name__=='__main__':
    for m,e in (('fork',False),('fork',True),('forkserver',False),('spawn',False)): asyncio.run(main(m,e))
