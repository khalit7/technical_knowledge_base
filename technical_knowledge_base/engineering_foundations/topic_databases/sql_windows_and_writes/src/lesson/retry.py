import sys, psycopg

def charge(conn, message_id, user_id, amount):
    """Charge once. True if this call did it."""
    with conn.transaction():
        new = conn.execute(
            """INSERT INTO charges VALUES (%s, %s, %s)
               ON CONFLICT (message_id) DO NOTHING
               RETURNING amount""",
            (message_id, user_id, amount)).fetchone()
        if new is None:       # the charge is there already
            return False
        paid = conn.execute(
            """UPDATE credits SET balance = balance - %s
               WHERE user_id = %s""",
            (amount, user_id))
        if paid.rowcount != 1:       # nobody paid: undo both
            raise RuntimeError("no balance changed")
        return True

with psycopg.connect(sys.argv[1], autocommit=True) as conn:
    for attempt in 1, 2, 3:
        did_it = charge(conn, message_id=8, user_id=2, amount=32)
        row = conn.execute(
            "SELECT balance FROM credits WHERE user_id = 2").fetchone()
        print("attempt", attempt, "charged now:", did_it,
              "credits:", row[0])
