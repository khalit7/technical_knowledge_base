import psycopg

address = "host=127.0.0.1 port=55400 user=postgres dbname=chat"
with psycopg.connect(address) as db:
    db.execute("""CREATE TABLE IF NOT EXISTS messages (
        id INTEGER GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
        chat_id INTEGER NOT NULL,
        sender TEXT NOT NULL,
        body TEXT NOT NULL)""")
    db.execute("INSERT INTO messages (chat_id, sender, body) "
               "VALUES (%s, %s, %s)", (4, "user", "Can I get my money back?"))
    rows = db.execute("SELECT id, sender, body FROM messages "
                      "WHERE chat_id = %s ORDER BY id", (4,))
    for row in rows:
        print(row)
