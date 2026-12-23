import queue, time, psycopg

DSN = "host=127.0.0.1 port=55411 dbname=chat user=app"
pool = queue.Queue()                      # a line of connections that are free
for _ in range(10):
    pool.put(psycopg.connect(DSN))

def ask_model(texts):
    time.sleep(5)                         # stands for a model that needs 5 seconds
    return "Here is your answer."

READ = "SELECT body FROM messages WHERE chat_id = %s ORDER BY id"
WRITE = """INSERT INTO messages (id, chat_id, sender, body, sent_at)
           VALUES (%s, %s, 'assistant', %s, now())"""

def keeps_it(message_id, chat_id):        # one connection for the whole request
    con = pool.get()                      # none free? then wait here
    texts = con.execute(READ, [chat_id]).fetchall()
    answer = ask_model(texts)             # the connection does nothing for 5 seconds
    con.execute(WRITE, [message_id, chat_id, answer])
    con.commit()
    pool.put(con)

def gives_it_back(message_id, chat_id):   # two short transactions
    con = pool.get()
    texts = con.execute(READ, [chat_id]).fetchall()
    con.commit()
    pool.put(con)
    answer = ask_model(texts)             # no connection is needed here
    con = pool.get()
    con.execute(WRITE, [message_id, chat_id, answer])
    con.commit()
    pool.put(con)
