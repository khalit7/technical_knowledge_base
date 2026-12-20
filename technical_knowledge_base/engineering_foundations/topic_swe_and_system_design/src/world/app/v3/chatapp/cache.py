"""Cache-aside in Redis for the read path (lesson 6): look in the cache, on a miss read the database and fill the cache.
Three ways to handle a miss on a hot key (the stampede):
  none         every missing request reads the database;
  lock         one request takes a Redis lock (SET NX) and rebuilds; the others poll the cache until it is filled;
  singleflight requests in this process wait on the one rebuild already in flight (an in-process future)."""
import asyncio
import json

from . import metrics as M


class Cache:
    def __init__(self, redis):
        self.r = redis
        self.inflight = {}

    async def get_or_load(self, key, ttl_s, load, mode="none"):
        v = await self.r.get(key)
        if v is not None:
            M.CACHE.labels("hit").inc()
            return json.loads(v), "hit"
        M.CACHE.labels("miss").inc()
        if mode == "singleflight":
            fut = self.inflight.get(key)
            if fut is not None:
                return await asyncio.shield(fut), "coalesced"
            fut = asyncio.get_running_loop().create_future()
            self.inflight[key] = fut
            try:
                val = await load()
                await self.r.set(key, json.dumps(val), ex=ttl_s)
                fut.set_result(val)
                return val, "miss"
            except Exception as e:
                fut.set_exception(e)
                fut.exception()  # mark retrieved
                raise
            finally:
                self.inflight.pop(key, None)
        if mode == "lock":
            got = await self.r.set(key + ":lock", "1", nx=True, px=5000)
            if not got:
                for _ in range(500):  # bounded wait for the rebuilder: up to 5 s
                    await asyncio.sleep(0.01)
                    v = await self.r.get(key)
                    if v is not None:
                        return json.loads(v), "waited"
        val = await load()
        await self.r.set(key, json.dumps(val), ex=ttl_s)
        if mode == "lock":
            await self.r.delete(key + ":lock")
        return val, "miss"

    async def invalidate(self, prefix_key):
        await self.r.delete(prefix_key)
