USED = '''SELECT c.model_id, SUM(m.tokens) FROM chats c JOIN messages m ON m.chat_id = c.id
          WHERE c.user_id = %s GROUP BY c.model_id ORDER BY c.model_id'''

flight = SingleFlight()                                  # one for the whole program

async def used(user_id):                                 # every request calls this
    key = f'used:{user_id}'
    copy = await cache.get(key)                          # look in Redis
    if copy is not None:
        return json.loads(copy)                          # a hit
    return await flight.get(key, load)                   # a miss: one asks, the others wait

async def load(key):                                     # ask PostgreSQL and store the answer
    user_id = int(key.split(':')[1])                     # 'used:778' -> 778
    answer = await db.execute(USED, (user_id,))
    rows = [list(row) for row in await answer.fetchall()]
    await cache.set(key, json.dumps(rows), ex=300)
    return rows
