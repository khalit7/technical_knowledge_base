"""Run the code of section 2 exactly as the built page prints it, against the course world's replica stack.

  OWNER=swe-l9 KB_SCRATCH=~/kb_data/swe/scratch python -B l9_printed.py
Checks: the balance read back with the position is the balance just written, 200 times without a pause; with no position
the copy answers; with the copy unable to replay (pg_wal_replay_pause) the primary answers; a user at zero credits gets no
row. Then the printed ALTER SYSTEM statement is accepted and shows up as the running setting."""
import asyncio
import html
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "../../../src/world/harness"))
os.environ.setdefault("OWNER", "swe-l9")
import asyncpg  # noqa: E402
import world as W  # noqa: E402

page = open(os.path.join(HERE, "../../index.html")).read()
blocks = [html.unescape(b) for b in re.findall(r'<pre class="code">(.*?)</pre>', page[page.index('id="t-read"'):page.index('id="t-adv"')], re.S)]
code, sql = blocks
ns = {}
exec(code, ns)


async def main():
    p, r = await asyncpg.connect("postgresql://app:app@127.0.0.1:55432/app"), await asyncpg.connect("postgresql://app:app@127.0.0.1:55433/app")
    await p.execute("UPDATE credits SET balance = 1000 WHERE user_id = 7")
    for _ in range(200):
        row, pos = await ns["spend"](p, 7)
        assert await ns["read_balance"](p, r, 7, pos) == row["balance"]
    await asyncio.sleep(0.2)
    assert await ns["read_balance"](None, r, 7, None) == 800          # no position: only the copy is asked
    await r.execute("SELECT pg_wal_replay_pause()")
    row, pos = await ns["spend"](p, 7)
    assert await ns["read_balance"](p, r, 7, pos) == 799 and await ns["read_balance"](p, r, 7, None) == 800
    await r.execute("SELECT pg_wal_replay_resume()")
    await p.execute("UPDATE credits SET balance = 0 WHERE user_id = 7")
    assert (await ns["spend"](p, 7))[0] is None
    for line in re.sub(r"--.*", "", sql).split(";"):
        if line.strip():
            await p.execute(line)
    await asyncio.sleep(0.5)
    q = await asyncpg.connect("postgresql://app:app@127.0.0.1:55432/app")
    print("running setting:", await q.fetchval("SHOW synchronous_standby_names"))
    for c in (p, q, r):
        await c.close()

with W.Lab("replica", services=["pg", "pg-replica"]):
    asyncio.run(main())
print("printed code: ok")
