"""The credit top-up job of lesson 12's incident: it renews the credits of paying users in batches of 100, and asks the payment
provider about each user (simulated: a wait of 60 ms). FIXED=0 is the bug: one transaction per batch, with the calls inside it, so
the first user's row stays locked until the last call is back. FIXED=1 calls first, then updates one user in its own statement.
Runs until it is stopped."""
import asyncio
import json
import os
import random
import time
from datetime import datetime, timezone

import asyncpg

FIXED, BATCH, ACTIVE = os.environ.get("FIXED") == "1", 100, 1000


def say(**kw):
    print(json.dumps({"time": datetime.now(timezone.utc).isoformat(timespec="milliseconds"), "service": "credit-topup", **kw}), flush=True)


async def ask_payment_provider(user):
    await asyncio.sleep(0.06)


TOP_UP = "UPDATE credits SET balance = balance + 10 WHERE user_id = $1"


async def one_transaction(db, users):
    async with db.transaction():
        for user in users:
            await ask_payment_provider(user)
            await db.execute(TOP_UP, user)


async def one_by_one(db, users):
    for user in users:
        await ask_payment_provider(user)
        await db.execute(TOP_UP, user)


async def main():
    db = await asyncpg.connect(os.environ["DSN"], server_settings={"application_name": "credit-topup"})
    rng, pid = random.Random(12), db.get_server_pid()
    while True:
        users = rng.sample(range(1, ACTIVE + 1), ACTIVE)
        for i in range(0, ACTIVE, BATCH):
            t = time.perf_counter()
            await (one_by_one if FIXED else one_transaction)(db, users[i:i + BATCH])
            say(message="batch done", users=BATCH, seconds=round(time.perf_counter() - t, 2), transactions=BATCH if FIXED else 1, db_pid=pid)


asyncio.run(main())
