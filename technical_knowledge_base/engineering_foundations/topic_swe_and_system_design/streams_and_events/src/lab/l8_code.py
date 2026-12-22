"""The statements and functions lesson 8 prints, run by l8_runs.py as printed. `crash(where)` marks the points where the
runs kill the process (SIGKILL, by itself); in production it is not there. Database driver: psycopg 3 (its parameters are
written %s; the page prints the SQL with lesson 2's $1, $2). Broker client: confluent-kafka."""
import json

EVENT_TOPIC = "messages"
nothing = lambda where: None


# ---- the two dual writes (section 1) ----------------------------------------------------------------------------------
def store_message(cur, user_id, conversation_id, content):
    """The app's first transaction, as lesson 2 and the app's send handler have it: spend a credit, store the message."""
    cur.execute("UPDATE credits SET balance = balance - 1 WHERE user_id = %s AND balance >= 1 RETURNING balance", (user_id,))
    if cur.fetchone() is None:
        raise RuntimeError("no credit")
    cur.execute("INSERT INTO messages (conversation_id, role, content) VALUES (%s, 'user', %s) RETURNING id",
                (conversation_id, content))
    return cur.fetchone()[0]


def publish(producer, user_id, event):
    """Send one event, keyed by the user, and wait until Kafka has it (flush returns once every send is answered)."""
    errors = []
    producer.produce(EVENT_TOPIC, key=str(user_id), value=json.dumps(event),
                     on_delivery=lambda err, msg: errors.append(err) if err else None)
    if producer.flush(60) or errors:
        raise RuntimeError(f"not published: {errors}")


def send_commit_first(conn, producer, user_id, conversation_id, content, crash=nothing):
    with conn.transaction(), conn.cursor() as cur:
        mid = store_message(cur, user_id, conversation_id, content)
    crash("between")
    publish(producer, user_id, {"message_id": mid, "user_id": user_id})


def send_publish_first(conn, producer, user_id, conversation_id, content, crash=nothing):
    with conn.transaction(), conn.cursor() as cur:
        mid = store_message(cur, user_id, conversation_id, content)
        publish(producer, user_id, {"message_id": mid, "user_id": user_id})
        crash("between")


# ---- the outbox (section 5) -------------------------------------------------------------------------------------------
def send_outbox(conn, user_id, conversation_id, content, crash=nothing, extra=None):
    with conn.transaction(), conn.cursor() as cur:
        mid = store_message(cur, user_id, conversation_id, content)
        cur.execute("INSERT INTO outbox (topic, payload) VALUES ('messages', %s::jsonb)",
                    (json.dumps({"message_id": mid, "user_id": user_id, **(extra or {})}),))
    crash("between")


RELAY_READ = """SELECT id, topic, payload FROM outbox
WHERE published_at IS NULL ORDER BY id LIMIT %s FOR UPDATE"""
RELAY_MARK = "UPDATE outbox SET published_at = now() WHERE id = ANY(%s)"


def relay_once(conn, producer, batch=10, crash=nothing, lock=RELAY_READ):
    """One pass of the relay: read the oldest unpublished rows, publish them in order, wait for Kafka, mark them."""
    with conn.transaction(), conn.cursor() as cur:
        cur.execute(lock, (batch,))
        rows = cur.fetchall()
        errors = []
        for _id, topic, payload in rows:
            producer.produce(topic, key=str(payload["user_id"]), value=json.dumps(payload),
                             on_delivery=lambda err, msg: errors.append(err) if err else None)
        if producer.flush(60) or errors:              # not all acknowledged: raise, so nothing is marked
            raise RuntimeError(f"not published: {errors}")
        if rows:
            crash("relay")
            cur.execute(RELAY_MARK, ([r[0] for r in rows],))
    return len(rows)


# ---- the idempotent consumer (section 5) ------------------------------------------------------------------------------
def count_event(conn, event, crash=nothing, naive=False):
    """The usage service's work for one event, in its own database: record the message's id and add 1, together."""
    with conn.transaction(), conn.cursor() as cur:
        cur.execute("INSERT INTO counted (message_id) VALUES (%s) ON CONFLICT DO NOTHING RETURNING 1", (event["message_id"],))
        new = cur.fetchone() is not None
        if new:
            cur.execute("INSERT INTO usage (user_id, messages) VALUES (%s, 1) "
                        "ON CONFLICT (user_id) DO UPDATE SET messages = usage.messages + 1", (event["user_id"],))
        if naive:    # the run also keeps the count a service without the check would have: +1 on every delivery
            cur.execute("INSERT INTO usage_nocheck (user_id, messages) VALUES (%s, 1) "
                        "ON CONFLICT (user_id) DO UPDATE SET messages = usage_nocheck.messages + 1", (event["user_id"],))
        crash("inside")
    return new


# ---- the saga (section 6): three services, each with its own database, each call safe to repeat --------------------------
def charge(pay, saga_id, user_id):
    pay.execute("INSERT INTO charges (saga_id, user_id, cents, status) VALUES (%s, %s, 2000, 'charged') "
                "ON CONFLICT (saga_id) DO NOTHING", (saga_id, user_id))
    return "raise_quota"


def raise_quota(use, saga_id, user_id):
    with use.transaction(), use.cursor() as cur:
        cur.execute("INSERT INTO upgrades (saga_id, outcome) SELECT %s, CASE WHEN suspended THEN 'refused' ELSE 'raised' END "
                    "FROM accounts WHERE user_id = %s ON CONFLICT (saga_id) DO NOTHING RETURNING outcome", (saga_id, user_id))
        row = cur.fetchone()
        if row and row[0] == "raised":
            cur.execute("UPDATE accounts SET monthly_quota = 10000 WHERE user_id = %s", (user_id,))
        if row is None:                                         # a repeat: give the first answer again
            cur.execute("SELECT outcome FROM upgrades WHERE saga_id = %s", (saga_id,))
            row = cur.fetchone()
    return "send_receipt" if row[0] == "raised" else "refund"


def refund(pay, saga_id, user_id):
    pay.execute("UPDATE charges SET status = 'refunded' WHERE saga_id = %s AND status = 'charged'", (saga_id,))
    return "refused"


def send_receipt(mail, saga_id, user_id):
    mail.execute("INSERT INTO emails (saga_id, user_id) VALUES (%s, %s) ON CONFLICT (saga_id) DO NOTHING", (saga_id, user_id))
    return "done"


CLAIM_SAGA = """UPDATE sagas SET claim_no = claim_no + 1, lease_until = now() + make_interval(secs => %s)
WHERE id = (SELECT id FROM sagas
            WHERE step NOT IN ('done', 'refused') AND (lease_until IS NULL OR lease_until < now())
            ORDER BY id LIMIT 1 FOR UPDATE SKIP LOCKED)
RETURNING id, user_id, step, claim_no"""
NEXT_STEP = "UPDATE sagas SET step = %s WHERE id = %s AND claim_no = %s RETURNING 1"


def run_saga(app, steps, saga, crash=nothing):
    """steps: {name: function(saga_id, user_id) -> the next step's name}. Do the current step, then record the next one."""
    saga_id, user_id, step, claim_no = saga
    while step not in ("done", "refused"):
        step = steps[step](saga_id, user_id)                    # the call to the service, keyed by saga_id
        crash("saga")
        if app.execute(NEXT_STEP, (step, saga_id, claim_no)).fetchone() is None:
            return None                                         # another worker holds this saga now
    return step
