"""The database layer: one connection pool to the primary, optionally one to a read replica, and the app's queries.
asyncpg on purpose: its pool resets each connection on release (one extra round trip per request), which a trace in
lesson 12 finds and lesson 11's injected latency doubles."""
import asyncpg

RECENT = """
SELECT m.id, m.role, m.content, m.tokens, m.created_at
FROM messages m JOIN conversations c ON c.id = m.conversation_id
WHERE m.conversation_id = $1 AND c.user_id = $2
ORDER BY m.id DESC LIMIT $3"""

# The same read, made slow on purpose for the cache and fault labs (lab knob db_slow_ms): pg_sleep inside the query.
RECENT_SLOW = """
SELECT m.id, m.role, m.content, m.tokens, m.created_at
FROM messages m JOIN conversations c ON c.id = m.conversation_id, pg_sleep($4::float / 1000)
WHERE m.conversation_id = $1 AND c.user_id = $2
ORDER BY m.id DESC LIMIT $3"""


async def make_pools(settings):
    primary = await asyncpg.create_pool(settings.dsn, min_size=settings.pool_size, max_size=settings.pool_size)
    replica = None
    if settings.read_dsn:
        replica = await asyncpg.create_pool(settings.read_dsn, min_size=settings.pool_size, max_size=settings.pool_size)
    return primary, replica


async def recent_messages(pool, conversation_id, user_id, limit, slow_ms=0):
    if slow_ms:
        rows = await pool.fetch(RECENT_SLOW, conversation_id, user_id, limit, slow_ms)
    else:
        rows = await pool.fetch(RECENT, conversation_id, user_id, limit)
    return [{"id": r["id"], "role": r["role"], "content": r["content"], "tokens": r["tokens"],
             "created_at": r["created_at"].isoformat()} for r in reversed(rows)]


async def owner_of(conn, conversation_id):
    return await conn.fetchval("SELECT user_id FROM conversations WHERE id = $1", conversation_id)


async def spend_credits(conn, user_id, cost):
    """One statement, so two requests at once cannot both read the old balance (lesson 2's lost update is the
    read-then-write version of this). Returns the new balance, or None when the user cannot pay."""
    return await conn.fetchval(
        "UPDATE credits SET balance = balance - $2 WHERE user_id = $1 AND balance >= $2 RETURNING balance",
        user_id, cost)


async def refund_credits(conn, user_id, cost):
    await conn.execute("UPDATE credits SET balance = balance + $2 WHERE user_id = $1", user_id, cost)


async def add_message(conn, conversation_id, role, content, tokens):
    return await conn.fetchval(
        "INSERT INTO messages (conversation_id, role, content, tokens) VALUES ($1, $2, $3, $4) RETURNING id",
        conversation_id, role, content, tokens)


async def history(conn, conversation_id, n):
    rows = await conn.fetch(
        "SELECT role, content FROM messages WHERE conversation_id = $1 ORDER BY id DESC LIMIT $2", conversation_id, n)
    return [{"role": r["role"], "content": r["content"]} for r in reversed(rows)]


async def claim_idempotency_key(conn, user_id, key):
    """True if this request is the first with this key; False if the key was seen before."""
    got = await conn.fetchval(
        "INSERT INTO idempotency_keys (user_id, key) VALUES ($1, $2) ON CONFLICT DO NOTHING RETURNING 1", user_id, key)
    return got == 1


async def stored_response(conn, user_id, key):
    return await conn.fetchval("SELECT response FROM idempotency_keys WHERE user_id = $1 AND key = $2", user_id, key)


async def store_response(conn, user_id, key, response_json):
    await conn.execute("UPDATE idempotency_keys SET response = $3::jsonb WHERE user_id = $1 AND key = $2",
                       user_id, key, response_json)


async def write_outbox(conn, topic, payload_json):
    await conn.execute("INSERT INTO outbox (topic, payload) VALUES ($1, $2::jsonb)", topic, payload_json)
