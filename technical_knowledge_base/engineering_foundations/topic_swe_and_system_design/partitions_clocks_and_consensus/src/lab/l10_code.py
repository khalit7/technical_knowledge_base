"""The code the page prints (section 9), exactly as l10_worker.py runs it. asyncpg for Postgres; etcd through its HTTP gateway.
etcd_call(path, body) posts JSON to the first node that answers. take_lock, take_office, set_home, newest_here and drop_copy are printed
on the page. In newest_here, put_copy and drop_copy, db is a connection to the machine itself, not to the map."""
import asyncio, base64

b64 = lambda s: base64.b64encode(s.encode()).decode()


async def renew(etcd_call, lease, ttl):
    while True:
        await asyncio.sleep(ttl / 3)
        await etcd_call("lease/keepalive", {"ID": lease})


async def take_lock(etcd_call, name, ttl):
    granted = await etcd_call("lease/grant", {"TTL": ttl})
    lease = granted["ID"]
    # renew from now on, also while we wait for the lock
    renewing = asyncio.create_task(renew(etcd_call, lease, ttl))
    got = await etcd_call("lock/lock",
                          {"name": b64(name), "lease": lease})
    found = await etcd_call("kv/range", {"key": got["key"]})
    token = int(found["kvs"][0]["create_revision"])
    return lease, got["key"], token, renewing


async def take_office(db, group, token, target):
    home = await db.fetchval(
        "UPDATE shard_map SET token = $2 "
        "WHERE grp = $1 AND token < $2 RETURNING home",
        group, token)
    # already on the target: that copy is the only one
    return None if home == target else home


async def set_home(db, group, token, home):
    done = await db.execute(
        "UPDATE shard_map SET home = $3 "
        "WHERE grp = $1 AND token = $2",
        group, token, home)
    return done == "UPDATE 1"


async def newest_here(db, group, token):
    done = await db.execute(
        "INSERT INTO group_tokens AS g VALUES ($1, $2) "
        "ON CONFLICT (grp) DO UPDATE SET token = $2 "
        "WHERE g.token <= $2", group, token)
    return done == "INSERT 0 1"


async def drop_copy(db, group, token):
    async with db.transaction():
        if not await newest_here(db, group, token):
            return False
        await db.execute(
            "DELETE FROM messages WHERE grp = $1", group)
        return True


async def put_copy(db, group, token, rows):
    async with db.transaction():
        if token is not None and not await newest_here(db, group, token):
            return False
        await db.execute("DELETE FROM messages WHERE grp = $1", group)    # what an earlier move may have left here
        await db.executemany("INSERT INTO messages VALUES ($1, $2, $3)", rows)
        return True


async def set_home_unfenced(db, group, home):
    await db.execute("UPDATE shard_map SET home = $2 WHERE grp = $1", group, home)
    return True
