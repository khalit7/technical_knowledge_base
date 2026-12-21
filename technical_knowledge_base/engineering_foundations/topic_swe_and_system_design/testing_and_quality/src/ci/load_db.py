"""Load the app's schema and the seeded world into the database at TEST_DSN (CI's integration job)."""
import asyncio
import os
import time

import asyncpg


async def main():
    conn = await asyncpg.connect(os.environ["TEST_DSN"])
    t = time.perf_counter()
    for f in ("app/schema.sql", "app/seed.sql"):
        await conn.execute(open(f).read())
    await conn.close()
    print(f"schema and seed loaded in {time.perf_counter() - t:.1f} s")

asyncio.run(main())
