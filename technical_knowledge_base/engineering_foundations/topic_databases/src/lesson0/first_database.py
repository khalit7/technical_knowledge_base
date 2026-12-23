import sqlite3

db = sqlite3.connect("chat.db")             # the whole database is this one file
db.execute("""CREATE TABLE IF NOT EXISTS messages (
    id INTEGER PRIMARY KEY,                 -- SQLite numbers the rows: 1, 2, 3
    chat_id INTEGER NOT NULL,
    sender TEXT NOT NULL,
    body TEXT NOT NULL)""")

def add_message(chat_id, sender, body):
    with db:                                # one transaction: all of it or none of it
        db.execute("INSERT INTO messages (chat_id, sender, body) VALUES (?, ?, ?)",
                   (chat_id, sender, body))

add_message(4, "user", "Can I get my money back?")
add_message(3, "user", "How do I say good morning and good night in Welsh?")
add_message(4, "assistant", "Yes. A refund takes about five days.")

for row in db.execute("SELECT id, sender, body FROM messages WHERE chat_id = ? ORDER BY id", (4,)):
    print(row)
