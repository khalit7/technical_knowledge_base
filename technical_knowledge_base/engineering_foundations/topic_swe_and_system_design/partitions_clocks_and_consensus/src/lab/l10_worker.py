"""One coordinator: takes the lock in etcd, moves group 5 from its present machine to TARGET, writes the shard map.
argv: name target check freeze ttl. check: 0 nobody checks a token; 1 the map does; 2 the map and every machine do.
freeze: 0 never; 1 right after etcd has confirmed that it still holds the lock, before the map is written; 2 after the map is
written, before the old copy is deleted. It stops itself (SIGSTOP, what a long pause looks like from outside).
Prints one JSON line per event."""
import asyncio, json, os, signal, sys, time
import asyncpg, httpx
import l10_code as C

PORTS = (52471, 52472, 52473)
NAME, (TARGET, CHECK, FREEZE, TTL) = sys.argv[1], map(int, sys.argv[2:6])
FENCED = CHECK > 0
G = 5


def say(ev, **k):
    print(json.dumps({"who": NAME, "ev": ev, "t": time.time(), **k}), flush=True)


async def main():
    http = httpx.AsyncClient(timeout=60)

    async def etcd_call(path, body):
        for p in PORTS:
            try:
                r = await http.post(f"http://127.0.0.1:{p}/v3/{path}", json=body)
                if r.status_code == 200:
                    return r.json()
            except httpx.HTTPError:
                pass
        raise RuntimeError("no etcd node answers")

    db = await asyncpg.connect("postgres://app:app@127.0.0.1:55532/app")
    machine = {i: await asyncpg.connect("postgres://app:app@127.0.0.1:55532/app", server_settings={"search_path": f"m{i}"}) for i in (1, 2, 3)}
    say("waiting")
    lease, key, token, ka = await C.take_lock(etcd_call, "coordinator", TTL)

    say("lock", token=token)
    if FENCED:
        home = await C.take_office(db, G, token, TARGET)
    else:
        home = await db.fetchval("SELECT home FROM shard_map WHERE grp=$1", G); home = None if home == TARGET else home
    say("read", home=home)
    if home is None:   # a newer coordinator is in office, or the group is already on TARGET
        ka.cancel(); await etcd_call("lease/revoke", {"ID": lease})
        now = await db.fetchrow("SELECT home, token FROM shard_map WHERE grp=$1", G)
        return say("already_there" if now["home"] == TARGET and (now["token"] == token or not FENCED) else "refused", at="take_office")
    # copy the group's messages to the new machine (each "machine" is a schema here); safe to repeat
    rows = [tuple(r) for r in await machine[home].fetch("SELECT * FROM messages WHERE grp=$1", G)]
    if not await C.put_copy(machine[TARGET], G, token if CHECK == 2 else None, rows):
        return say("refused", at="put_copy")
    still = bool((await etcd_call("kv/range", {"key": key})).get("kvs"))
    say("checked", holds_lock=still)
    if FREEZE == 1:
        os.kill(os.getpid(), signal.SIGSTOP)
        say("woke")
    ok = await C.set_home(db, G, token, TARGET) if FENCED else await C.set_home_unfenced(db, G, TARGET)
    say("map_written" if ok else "refused", home=TARGET)
    if ok:
        if FREEZE == 2:
            os.kill(os.getpid(), signal.SIGSTOP)
            say("woke")
        if CHECK == 2:
            say("deleted" if await C.drop_copy(machine[home], G, token) else "delete_refused", machine=home)
        else:
            await machine[home].execute("DELETE FROM messages WHERE grp=$1", G); say("deleted", machine=home)
    ka.cancel()
    try:
        await etcd_call("lease/revoke", {"ID": lease})   # gives the lock back; an expired lease is already gone
    except RuntimeError:
        pass
    say("done")

asyncio.run(main())
