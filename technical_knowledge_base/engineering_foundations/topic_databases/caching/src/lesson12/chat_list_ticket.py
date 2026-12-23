import uuid

def chat_list(user_id):
    key = f'chats:{user_id}'
    copy = cache.get(key)
    if copy is not None and not copy.startswith('ticket'):
        return 'hit', json.loads(copy)
    ticket = f'ticket {uuid.uuid4()}'            # a text that no other request has
    cache.set(key, ticket, nx=True, ex=10)       # leave it, but only if the key is empty
    rows = db.execute('SELECT id, title FROM chats WHERE user_id = %s'
                      ' ORDER BY started_at DESC', (user_id,)).fetchall()
    rows = [list(row) for row in rows]
    # store it, but only if our ticket is still there:
    cache.set(key, json.dumps(rows), ifeq=ticket, ex=300)
    return 'miss', rows
