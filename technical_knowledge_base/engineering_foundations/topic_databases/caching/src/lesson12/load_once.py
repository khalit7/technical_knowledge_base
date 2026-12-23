async def load_once(cache, key, ask):
    ticket = f'ticket {uuid.uuid4()}'
    while True:
        if await cache.set(key, ticket, nx=True, ex=10):               # we have the ticket: we ask
            answer = await ask(key)
            await cache.set(key, answer, ifeq=ticket, ex=300)
            return answer
        await asyncio.sleep(0.02)                                      # somebody else asks: wait 20 ms,
        copy = await cache.get(key)                                    # then look again
        if copy is not None and not copy.startswith('ticket'):
            return copy
