import json, sys
import psycopg, redis

db = psycopg.connect(sys.argv[1], autocommit=True)    # the address of the database
cache = redis.Redis(port=int(sys.argv[2]), decode_responses=True)    # text, not bytes

def chat_list(user_id):
    key = f'chats:{user_id}'
    copy = cache.get(key)                             # 1. look in the cache
    if copy is not None:
        return 'hit', json.loads(copy)
    # 2. a miss: ask the database
    rows = db.execute('SELECT id, title FROM chats WHERE user_id = %s'
                      ' ORDER BY started_at DESC', (user_id,)).fetchall()
    rows = [list(row) for row in rows]
    cache.set(key, json.dumps(rows))                  # 3. store the answer for the next request
    return 'miss', rows

def rename(user_id, chat_id, title):
    db.execute('UPDATE chats SET title = %s WHERE id = %s AND user_id = %s', (title, chat_id, user_id))
    cache.delete(f'chats:{user_id}')                  # the copy is old now: remove it

print(*chat_list(1))
print(*chat_list(1))
rename(1, 1, 'Brown rice')
print(*chat_list(1))
print(*chat_list(1))
