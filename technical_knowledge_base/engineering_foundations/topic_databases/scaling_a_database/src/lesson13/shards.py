import psycopg

PORTS = [55423, 55424, 55425, 55426]            # server 0, 1, 2, 3
servers = [psycopg.connect(host="127.0.0.1", port=p, user="postgres",
                           dbname="chat", autocommit=True) for p in PORTS]

def server_of(user_id):
    return servers[user_id % 4]                 # the rule

def one(user_id, sql, args):                    # the question names a user
    return server_of(user_id).execute(sql, args).fetchall()

def every(sql, args=()):                        # it does not: ask them all
    rows = []
    for s in servers:
        rows += s.execute(sql, args).fetchall()
    return rows

def chat_list(user_id):
    return one(user_id, "SELECT id, title FROM chats WHERE user_id = %s "
                        "ORDER BY started_at DESC LIMIT 20", [user_id])

def tokens_per_day():
    total = {}
    for day, tokens in every("SELECT sent_at::date, SUM(tokens) "
                             "FROM messages GROUP BY 1"):
        total[day] = total.get(day, 0) + (tokens or 0)      # add the parts
    return total
