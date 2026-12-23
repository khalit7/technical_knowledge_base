"""Every run of lesson 9, on PostgreSQL 18.7 (the course's world, template 'empty', port 55409); writes l9.json.
Usage: ~/kb_data/db/env/bin/python -B measure.py   (about 20 s). Two-session runs go through the world's sessions.py: each is played three times and must give
the same record; a fourth time with a third session that asks, after every step, what is committed (it must not change anything either)."""
import json, os, re, signal, subprocess, sys, time
HERE = os.path.dirname(os.path.abspath(__file__)); WORLD = os.path.abspath(HERE + '/../../../src/world'); sys.path.insert(0, WORLD); sys.dont_write_bytecode = True
from dbw import World, split
from sessions import play, show
import psycopg
FOLDER, PORT = '~/kb_data/db/lessons/l9', int(os.environ.get('L9_PORT', 55409)); A, B = 'first', 'second'
RC, RR, SER = 'READ COMMITTED', 'REPEATABLE READ', 'SERIALIZABLE'
begin = lambda level=None: 'BEGIN' + (f' ISOLATION LEVEL {level}' if level else '')
BAL = lambda u=2: f'SELECT balance FROM credits WHERE user_id = {u}'; SET = lambda v, u=2: f'UPDATE credits SET balance = {v} WHERE user_id = {u}'
COUNT = lambda u=2: f'SELECT COUNT(*) FROM chats WHERE user_id = {u}'; NEW = lambda i, u=2: f"INSERT INTO chats VALUES ({i}, {u}, 1, 'New chat', '2026-03-04 12:00:00')"
USER = 'SELECT id FROM users WHERE id = 2 FOR UPDATE'
REPLY = "INSERT INTO messages VALUES (9, 4, 7, 'assistant', 'Yes. Open Settings, choose the order and press Refund. The money is back in about five days.', {}, '2026-03-03 10:25:00')"
KARIM, BOTH, CHATS = BAL(), 'SELECT (SELECT balance FROM credits WHERE user_id = 1), (SELECT balance FROM credits WHERE user_id = 2)', COUNT()
STATE = 'SELECT (SELECT COUNT(*) FROM messages), (SELECT balance FROM credits WHERE user_id = 2)'
def lost(level, end): return [(A, begin(level)), (B, begin(level)), (A, BAL()), (B, BAL()), (A, SET(40)), (B, SET(60)), (A, 'COMMIT')] + end
def report(level): return [(A, begin(level)), (A, BAL(1)), (B, 'BEGIN'), (B, SET('balance - 100', 1)), (B, SET('balance + 100', 2)), (B, 'COMMIT'), (A, BAL(2)), (A, 'COMMIT')]
def skew(l1, l2, u2=2): return [(A, begin(l1)), (B, begin(l2)), (A, COUNT()), (B, COUNT(u2)), (A, NEW(6)), (B, NEW(7, u2)), (A, 'COMMIT'), (B, 'COMMIT')]
def lock(level, end): return [(A, begin(level)), (B, begin(level)), (A, USER), (B, USER), (A, COUNT()), (A, NEW(6)), (A, 'COMMIT'), (B, COUNT())] + end
RUNS = {   # name: (steps, what the third session asks after every step)
    'lost': (lost(RC, [(B, 'COMMIT')]), KARIM),
    'repair update': ([(A, begin(RC)), (B, begin(RC)), (A, SET('balance - 50')), (B, SET('balance - 30')), (A, 'COMMIT'), (B, 'COMMIT')], KARIM),
    'too much': ([(A, begin(RC)), (B, begin(RC)), (A, SET('balance - 50') + ' AND balance >= 50'), (B, SET('balance - 60') + ' AND balance >= 60'), (A, 'COMMIT'), (B, 'COMMIT')], KARIM),
    'repair lock': ([(A, begin(RC)), (B, begin(RC)), (A, BAL() + ' FOR UPDATE'), (B, BAL() + ' FOR UPDATE'), (A, SET(40)), (A, 'COMMIT'), (B, SET(10)), (B, 'COMMIT')], KARIM),
    'repair level': (lost(RR, [(B, 'ROLLBACK'), (B, begin(RR)), (B, BAL()), (B, SET(10)), (B, 'COMMIT')]), KARIM),
    'level, subtract': ([(A, begin(RR)), (B, begin(RR)), (A, BAL()), (B, BAL()), (A, SET('balance - 50')), (A, 'COMMIT'), (B, SET('balance - 30')), (B, BAL()), (B, 'COMMIT')], KARIM),
    'level, first rolls back': ([(A, begin(RR)), (B, begin(RR)), (A, BAL()), (B, BAL()), (A, SET(40)), (B, SET(60)), (A, 'ROLLBACK'), (B, 'COMMIT')], KARIM),
    'serializable, lost': (lost(SER, [(B, 'ROLLBACK')]), KARIM),
    'report RC': (report(RC), BOTH), 'report RR': (report(RR), BOTH), 'report SER': (report(SER), BOTH),
    'snapshot starts': ([(A, begin(RR)), (B, SET(40)), (A, BAL()), (B, SET(20)), (A, BAL()), (A, 'COMMIT'), (A, BAL())], KARIM),
    'read uncommitted': ([(A, begin('READ UNCOMMITTED')), (B, 'BEGIN'), (B, SET(40)), (A, BAL()), (B, 'ROLLBACK'), (A, 'COMMIT')], KARIM),
    'skew RC': (skew(RC, RC), CHATS), 'skew RR': (skew(RR, RR), CHATS), 'skew SER': (skew(SER, SER)[:-1] + [(B, 'COMMIT'), (B, begin(SER)), (B, COUNT()), (B, 'ROLLBACK')], CHATS),
    'level, for update': ([(A, begin(RR)), (B, begin(RR)), (A, BAL()), (B, BAL()), (A, SET(40)), (A, 'COMMIT'), (B, BAL() + ' FOR UPDATE'), (B, 'ROLLBACK')], KARIM),
    'snapshot starts at an UPDATE': ([(A, begin(RR)), (A, SET('balance - 1', 1)), (B, SET(40)), (A, BAL()), (A, 'COMMIT')], KARIM),
    'skew SER, early': ([(A, begin(SER)), (B, begin(SER)), (A, COUNT()), (B, COUNT()), (A, NEW(6)), (A, 'COMMIT'), (B, NEW(7)), (B, 'ROLLBACK')], CHATS),
    'SER, one way': ([(A, begin(SER)), (B, begin(SER)), (A, COUNT()), (B, NEW(7)), (A, NEW(6)), (B, 'COMMIT'), (A, 'COMMIT')], CHATS),
    'who waits': ([(A, 'BEGIN'), (A, SET('balance - 50')), (B, BAL()), (B, NEW(6)), (B, SET('balance - 30')), (A, 'COMMIT')], KARIM),
    'skew mixed': (skew(SER, RR), CHATS), 'skew other user': (skew(SER, SER, 3), CHATS),
    'skew lock RC': (lock(RC, [(B, 'ROLLBACK')]), CHATS), 'skew lock RR': (lock(RR, [(B, NEW(7)), (B, 'COMMIT')]), CHATS)}
RESET = 'DELETE FROM messages WHERE id > 8; DELETE FROM chats WHERE id > 5; UPDATE credits SET balance = 500 WHERE user_id = 1; UPDATE credits SET balance = 90 WHERE user_id = 2'
core = lambda r: [{k: v for k, v in e.items() if k in ('session', 'sql', 'status', 'rows', 'error', 'code')} for e in r]
out = {'runs': {}}

def two(w, name, steps, ask):
    again = []
    for _ in range(3): w.run(RESET); again.append(play(w, [A, B], steps))
    assert all(r == again[0] for r in again), name
    w.run(RESET); start = [int(v) for v in w.rows(ask)[0]]; both = play(w, [A, 'look', B], [x for s in steps for x in (s, ('look', ask))])
    assert core(both[::2]) == core(again[0]), name + ': the third session changed something'
    r = {'steps': again[0], 'committed before': start, 'committed after each step': [e['rows'][0] for e in both[1::2]], 'at the end': [int(v) for v in w.rows(ask)[0]]}
    out['runs'][name] = r; print(f'\n{name}\n{show(again[0])}\n    committed after each step: {[start] + r["committed after each step"]}')

with World('empty', PORT, FOLDER) as w:
    out['server'] = w.one('SHOW server_version'); out['default level'] = w.one('SHOW default_transaction_isolation')
    for name, (steps, ask) in RUNS.items(): two(w, name, steps, ask)
    # ---- section 1: a program that is killed between its two statements, without and with a transaction
    child = "import os, signal, sys, psycopg\nc = psycopg.connect(sys.argv[1], autocommit=True)\nfor s in sys.argv[2:]: c.execute(s)\nos.kill(os.getpid(), signal.SIGKILL)"
    out['killed'] = {}
    for name, first in (('without', []), ('with', ['BEGIN'])):
        w.run(RESET); p = subprocess.run([sys.executable, '-c', child, w.dsn(), *first, REPLY.format(25)]); assert p.returncode == -signal.SIGKILL
        while w.one("SELECT COUNT(*) FROM pg_stat_activity WHERE datname = 'chat' AND pid <> pg_backend_pid()"): time.sleep(.01)
        out['killed'][name] = [int(v) for v in w.rows(STATE)[0]]
    # ---- section 1: the four steps, seen by request 1 itself and by everybody else; then an error in the middle
    w.run(RESET); c, look = w.connect(), w.connect(); seen = []
    for s in ['BEGIN', REPLY.format(25), SET('balance - 50'), 'COMMIT']: a = c.execute(s).statusmessage; seen.append({'sql': s, 'status': a, 'request 1': list(c.execute(STATE).fetchone()), 'others': list(look.execute(STATE).fetchone())})
    out['transaction'] = seen; c.close(); look.close(); w.run(RESET); err = []
    with w.connect() as c:
        for s in ['BEGIN', REPLY.format(60), SET('balance - 120'), BAL(), 'COMMIT']:
            try: k = c.execute(s); err.append({'sql': s, 'status': k.statusmessage, **({'rows': [list(r) for r in k.fetchall()]} if k.description else {})})
            except psycopg.Error as x: err.append({'sql': s, 'error': x.diag.message_primary, 'code': x.sqlstate})
    out['error'] = {'steps': err, 'at the end': [int(v) for v in w.rows(STATE)[0]]}
    # ---- section 7: the program of the page, five times; the first output is printed
    outputs = []
    for _ in range(5):
        w.run(RESET); r = subprocess.run([sys.executable, HERE + '/retry_charge.py', w.dsn()], capture_output=True, text=True); assert not r.returncode and not r.stderr, r.stderr
        outputs.append(r.stdout); assert w.one(BAL()) == 10
    out['retry'] = {'printed': outputs[0], 'all': outputs, 'balance each time': 10}
    # ---- in a real system: reserve, call the model, settle (the SQL file of the page)
    w.run(RESET); parts = re.split(r'\n-- the model answers:.*\n', open(HERE + '/reserve.sql').read()); look = w.connect(); res = [look.execute(BAL()).fetchone()[0]]
    for part in parts:
        with w.connect() as c:
            for s in split(part): c.execute(s)
        res.append(look.execute(BAL()).fetchone()[0])
    out['reserve'] = res; out['reserve messages'] = w.one('SELECT COUNT(*) FROM messages')
    # the clean-up job gives an old reservation back while the model still answers; then the program tries to settle
    w.run('DROP TABLE reservations; ' + RESET); st = {}; reserve, settle = [split(p) for p in parts]
    with w.connect() as c:
        for s in reserve: c.execute(s)
        st['reserved'] = look.execute(BAL()).fetchone()[0]
        job = "UPDATE reservations SET state = 'refunded' WHERE id = 1 AND state = 'open' AND created_at < now() - INTERVAL '10 minutes'"
        c.execute('BEGIN'); st['job at once'] = c.execute(job).statusmessage; c.execute('ROLLBACK')
        c.execute("UPDATE reservations SET created_at = created_at - INTERVAL '11 minutes'")
        c.execute('BEGIN'); st['job after 11 minutes'] = c.execute(job).statusmessage; c.execute(SET('balance + 40')); c.execute('COMMIT'); st['given back'] = look.execute(BAL()).fetchone()[0]
        c.execute('BEGIN'); st['settle afterwards'] = c.execute(settle[1]).statusmessage; c.execute('ROLLBACK')
        st['at the end'] = [int(v) for v in w.rows(STATE)[0]]
    out['job'] = st
    # ---- UPDATE 0 and COMMIT all the same: the answer is stored unpaid
    w.run(RESET); w.run(SET(40)); c = w.connect()
    for s in ['BEGIN', REPLY.format(30), SET('balance - 60') + ' AND balance >= 60', 'COMMIT']: a = c.execute(s).statusmessage
    out['update 0, committed'] = [int(v) for v in w.rows(STATE)[0]]; c.close()
    # ---- the outbox: charge and email text together; a sender that dies after sending and before marking sends twice
    w.run(RESET); box = split(open(HERE + '/outbox.sql').read()); mails = []; c = w.connect(); ob = {}
    for s in box[:-1]: c.execute(s)
    c.execute('ROLLBACK'); ob['balance after a rollback'] = w.one(BAL()); c.execute(box[0]) if not w.one("SELECT COUNT(*) FROM pg_tables WHERE tablename = 'outbox'") else None
    ob['rows after a rollback'] = w.one('SELECT COUNT(*) FROM outbox')
    for s in box[1:]: c.execute(s)
    ob['committed'] = [w.one('SELECT COUNT(*) FROM outbox'), w.one(BAL())]
    for dies in (True, False):
        for i, to in w.rows('SELECT id, recipient FROM outbox WHERE sent_at IS NULL'):
            mails.append(to)
            if not dies: c.execute(f'UPDATE outbox SET sent_at = now() WHERE id = {i}')
    ob['mails'] = len(mails); ob['left to send'] = w.one('SELECT COUNT(*) FROM outbox WHERE sent_at IS NULL'); out['outbox'] = ob; c.close()
    # ---- psycopg: isolation_level belongs to the connection; without autocommit a block after a query is a savepoint and a retry keeps the old snapshot
    LV = 'SHOW transaction_isolation'; c = w.connect(); c.isolation_level = psycopg.IsolationLevel.SERIALIZABLE; lv = []
    for _ in range(2):
        with c.transaction(): lv.append(c.execute(LV).fetchone()[0])
    lv.append(c.execute(LV).fetchone()[0]); c.close(); out['isolation_level: two blocks, then a plain statement'] = lv
    w.run(RESET); c = psycopg.connect(w.dsn()); c.isolation_level = psycopg.IsolationLevel.REPEATABLE_READ; c.execute(BAL()); w.run(SET(40)); tries = []
    for _ in range(3):
        try:
            with c.transaction(): tries.append(c.execute(BAL()).fetchone()[0]); c.execute(SET(60))
        except psycopg.Error as x: tries.append(x.sqlstate)
    c.rollback(); c.close(); out['retry inside an open transaction'] = tries
    look.close(); print(out['reserve messages'], st, out['update 0, committed'], ob, lv, tries, sep='\n')
    print(out['killed'], *seen, *err, outputs, res, sep='\n')
w.remove()
# ---- section 6, aside: a larger table with an index, two different users, SERIALIZABLE
with World('pg_small', PORT, FOLDER) as w:
    w.run('CREATE INDEX ON chats (user_id); ANALYZE chats'); n = w.one('SELECT MAX(id) FROM chats'); plan = w.explain(COUNT(100)); ends = []
    for _ in range(3):
        r = play(w, [A, B], [(A, begin(SER)), (B, begin(SER)), (A, COUNT(100)), (B, COUNT(900)), (A, NEW(n + 1, 100)), (B, NEW(n + 2, 900)), (A, 'COMMIT'), (B, 'COMMIT')])
        ends.append([e.get('code') or e['status'] for e in r[-2:]]); w.run(f'DELETE FROM chats WHERE id > {n}')
    near = []
    for _ in range(3):
        r = play(w, [A, B], [(A, begin(SER)), (B, begin(SER)), (A, COUNT(100)), (B, COUNT(101)), (A, NEW(n + 1, 100)), (B, NEW(n + 2, 101)), (A, 'COMMIT'), (B, 'COMMIT')])
        near.append([e.get('code') or e['status'] for e in r[-2:]]); w.run(f'DELETE FROM chats WHERE id > {n}')
    print(near); out['users 100 and 101, index'] = near
    out['two users, index'] = {'rows': w.one('SELECT COUNT(*) FROM chats'), 'plan': plan, 'commits': ends}; print(plan, ends)
w.remove(); json.dump(out, open(HERE + '/l9.json', 'w'), indent=1); print('written')
