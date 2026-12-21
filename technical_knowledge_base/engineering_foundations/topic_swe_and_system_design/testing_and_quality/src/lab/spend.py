"""Spending one credit, two ways, against two stores: lesson 3's double and integration tests.
read_then_write is lesson 2's broken handler: in one transaction on one connection, read the balance, check it in
Python, write back balance - 1. one_statement is the app's own (chatapp.db.spend_credits: one
UPDATE ... WHERE balance >= 1). FakeStore is an in-memory stand-in for Postgres (a fake); PgStore is the real thing,
reached through a pool of 10 connections like the app's.
FakeStore(pause=True) is the same fake with one `await asyncio.sleep(0)` between the read and the write: a fake whose
author modelled the round trip during which other requests run."""
import asyncio

from chatapp import db


class FakeStore:
    def __init__(self, pause=False):
        self.balances, self.pause = {}, pause

    async def create(self, balance):
        uid = len(self.balances) + 1
        self.balances[uid] = balance
        return uid

    async def balance(self, uid):
        return self.balances[uid]

    async def read_then_write(self, uid, cost=1):
        bal = self.balances[uid]                # the "SELECT"
        if self.pause:
            await asyncio.sleep(0)              # let other requests run, as a round trip to Postgres would
        if bal < cost:
            return False
        self.balances[uid] = bal - cost         # the "UPDATE ... SET balance = <value computed in Python>"
        return True

    async def one_statement(self, uid, cost=1):
        if self.balances[uid] >= cost:
            self.balances[uid] -= cost
            return True
        return False


class PgStore:
    def __init__(self, pool):
        self.pool = pool

    async def create(self, balance):
        uid = await self.pool.fetchval("INSERT INTO users (name) VALUES ('test') RETURNING id")
        await self.pool.execute("INSERT INTO credits (user_id, balance) VALUES ($1, $2)", uid, balance)
        return uid

    async def balance(self, uid):
        return await self.pool.fetchval("SELECT balance FROM credits WHERE user_id = $1", uid)

    async def read_then_write(self, uid, cost=1):
        async with self.pool.acquire() as conn, conn.transaction():
            bal = await conn.fetchval("SELECT balance FROM credits WHERE user_id = $1", uid)
            if bal < cost:
                return False
            await conn.execute("UPDATE credits SET balance = $2 WHERE user_id = $1", uid, bal - cost)
            return True

    async def one_statement(self, uid, cost=1):
        async with self.pool.acquire() as conn:
            return await db.spend_credits(conn, uid, cost) is not None     # the app's own statement
