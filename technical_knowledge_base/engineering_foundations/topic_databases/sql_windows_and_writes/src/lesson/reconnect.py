import sys, time, psycopg
# charge() is the function of the program above

for attempt in 1, 2, 3, 4, 5:
    try:
        with psycopg.connect(sys.argv[1], autocommit=True) as conn:
            did_it = charge(conn, message_id=8, user_id=2, amount=32)
            row = conn.execute(
                "SELECT balance FROM credits WHERE user_id = 2"
            ).fetchone()
        print("attempt", attempt, "charged now:", did_it,
              "credits:", row[0])
        break
    except psycopg.OperationalError as error:
        print("attempt", attempt, str(error).splitlines()[0])
        time.sleep(attempt)                # wait a little longer
else:
    raise SystemExit("not confirmed after 5 attempts")
