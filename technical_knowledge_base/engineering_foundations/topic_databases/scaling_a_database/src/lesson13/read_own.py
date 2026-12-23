import time
import psycopg

def connect(port):
    return psycopg.connect(host="127.0.0.1", port=port, user="postgres",
                           dbname="chat", autocommit=True)

primary, standby = connect(55413), connect(55423)

def write(sql, args):
    primary.execute(sql, args)
    # where does the log of the primary end now?
    return primary.execute("SELECT pg_current_wal_insert_lsn()::text").fetchone()[0]

def read(sql, args, position=None, wait=0.05):
    if position is None:                      # this user has not just written
        return standby.execute(sql, args).fetchall()
    end = time.time() + wait
    while time.time() < end:
        ready = standby.execute(
            "SELECT pg_last_wal_replay_lsn() >= %s::pg_lsn", [position]
        ).fetchone()[0]
        if ready:                             # the standby has repeated the write
            return standby.execute(sql, args).fetchall()
        time.sleep(0.001)
    return primary.execute(sql, args).fetchall()     # too late: ask the primary
