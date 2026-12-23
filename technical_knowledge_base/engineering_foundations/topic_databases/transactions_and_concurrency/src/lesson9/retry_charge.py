import random, sys, threading, time
import psycopg
from psycopg import errors

ADDRESS = sys.argv[1]          # for example "host=127.0.0.1 dbname=chat user=postgres"
RETRY = (errors.SerializationFailure, errors.DeadlockDetected)     # 40001 and 40P01

def run_transaction(conn, work, attempts=5):
    for attempt in range(1, attempts + 1):
        try:
            with conn.transaction():       # BEGIN, then COMMIT, or ROLLBACK after an error
                return work(conn)
        except RETRY as error:
            print(f"  attempt {attempt} refused: {error.sqlstate}")
            if attempt == attempts:
                raise                      # give up, and let the caller know
            time.sleep(random.uniform(0, 0.05 * 2 ** attempt))

def charge(cost):
    def work(conn):
        balance = conn.execute("SELECT balance FROM credits WHERE user_id = 2").fetchone()[0]
        time.sleep(0.5)                    # only for this test: makes the two requests overlap
        if balance < cost:
            raise ValueError("not enough credits")
        conn.execute("UPDATE credits SET balance = %s WHERE user_id = 2", (balance - cost,))
        return f"charged {cost}: {balance} to {balance - cost}"
    return work

def request(cost):
    with psycopg.connect(ADDRESS, autocommit=True) as conn:
        conn.isolation_level = psycopg.IsolationLevel.REPEATABLE_READ
        print(run_transaction(conn, charge(cost)))

threads = [threading.Thread(target=request, args=(cost,)) for cost in (50, 30)]
for t in threads: t.start()
for t in threads: t.join()
