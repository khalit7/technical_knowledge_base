import sys, psycopg

def pasted(conn, typed):          # wrong: the input becomes SQL
    return conn.execute(
        f"""SELECT id, title FROM chats
            WHERE user_id = 2 AND title = '{typed}'"""
    ).fetchall()

def with_parameter(conn, typed):  # right: the input stays a value
    return conn.execute(
        """SELECT id, title FROM chats
           WHERE user_id = 2 AND title = %s""", (typed,)
    ).fetchall()

with psycopg.connect(sys.argv[1], autocommit=True) as conn:
    for typed in "Money back", "' OR '1'='1", "Karim's trip":
        print("typed:", typed)
        for search in pasted, with_parameter:
            try:
                print("  ", search.__name__, search(conn, typed))
            except psycopg.Error as error:
                print("  ", search.__name__, "ERROR:",
                      error.diag.message_primary)
