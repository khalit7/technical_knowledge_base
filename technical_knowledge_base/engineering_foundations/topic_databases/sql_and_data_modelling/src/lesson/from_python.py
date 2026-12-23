import sys, psycopg

address = sys.argv[1]            # such as postgresql://app@localhost:5432/chat
chat_id = 4                      # in the app: from the request
with psycopg.connect(address) as conn:
    rows = conn.execute(
        "SELECT id, tokens FROM messages WHERE chat_id = %s ORDER BY id",
        (chat_id,)).fetchall()
print(rows)
