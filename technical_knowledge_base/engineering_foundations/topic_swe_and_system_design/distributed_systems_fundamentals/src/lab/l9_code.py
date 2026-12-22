"""The code lesson 9 prints: a spend on the primary that returns the log position of its commit, and a read that uses the
copy only when the copy has replayed that position. l9_runs.py runs exactly these functions (run "policy")."""


async def spend(primary, user_id):
    row = await primary.fetchrow(
        "UPDATE credits SET balance = balance - 1 "
        "WHERE user_id = $1 AND balance >= 1 RETURNING balance", user_id)
    position = await primary.fetchval("SELECT pg_current_wal_lsn()::text")
    return row, position          # the app sends the position back to the browser


async def read_balance(primary, copy, user_id, position):
    db = copy
    if position is not None:      # this user has written something
        caught_up = await copy.fetchval(
            "SELECT pg_last_wal_replay_lsn() >= $1::text::pg_lsn", position)
        if not caught_up:
            db = primary
    return await db.fetchval(
        "SELECT balance FROM credits WHERE user_id = $1", user_id)
