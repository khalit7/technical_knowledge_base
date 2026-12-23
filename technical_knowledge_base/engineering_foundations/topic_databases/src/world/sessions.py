"""Two (or more) PostgreSQL sessions, one numbered step at a time, in a fixed order; records what each saw and who waited for whom.

  play(w, ['first', 'second'], [('first', 'BEGIN'), ('second', 'BEGIN'), ('first', 'SELECT ...'), ...])

Each session is a real connection that receives exactly the text of the step. A step is over when its statement has answered, or when PostgreSQL itself says
that the session waits for another one (pg_blocking_pids, asked from a third connection): no sleeps, no guessing, the same record every time. The next step then goes
on; a session that waits can get no new step. When a later step lets it go on, its answer is recorded with that step's number.
Deadlock: whichever session's deadlock_timeout ends first is the one that gets the error. play sets 0.2 s for the last session named and 30 s for the others, so it is
always the last one; on a real server you cannot know. python sessions.py  -> runs/sessions.json (needs pg_small, port 55450)."""
import json, os, queue, threading, time
import psycopg
from dbw import World, plain
HERE = os.path.dirname(os.path.abspath(__file__))


class Session(threading.Thread):
    def __init__(self, w, name, deadlock):
        super().__init__(daemon=True); self.name_, self.c = name, w.connect(application_name=name); self.pid = self.c.info.backend_pid; self.todo = queue.Queue(); self.entry = None
        self.c.execute(f"SET deadlock_timeout = '{deadlock}'"); self.c.execute("SET lock_timeout = '60s'"); self.start()
    def run(self):
        while (e := self.todo.get()) is not None:
            try:
                k = self.c.execute(e['sql']); r = {'status': k.statusmessage}
                if k.description: r.update(cols=[d.name for d in k.description], rows=[[plain(v) for v in row] for row in k.fetchall()])
            except psycopg.Error as x: r = {'error': x.diag.message_primary, 'code': x.sqlstate}
            e.update(r); self.entry = None


def play(w, names, steps):
    look = w.connect(); s = {n: Session(w, n, '200ms' if n == names[-1] else '30s') for n in names}; who = {v.pid: k for k, v in s.items()}; out = []
    def settle(x):
        """Until x's statement has answered (None) or x waits for others (their names)."""
        while x.entry is not None:
            by = look.execute('SELECT pg_blocking_pids(%s)', [x.pid]).fetchone()[0]
            if by and x.entry is not None: return sorted(who.get(p, 'another session') for p in by)
            time.sleep(.002)
    try:
        for n, (name, sql) in enumerate(steps, 1):
            x = s[name]
            if x.entry is not None: raise RuntimeError(f'step {n}: {name} still waits (step {x.entry["step"]})')
            e = {'step': n, 'session': name, 'sql': sql}; out.append(e); waiting = [y for y in s.values() if y.entry is not None]; x.entry = e; x.todo.put(e); by = settle(x)
            if by:
                e['waits for'] = by
                if any(name in (settle(s[b]) or []) for b in by if b in s):            # a circle: PostgreSQL breaks it by itself
                    while all(y.entry is not None for y in waiting + [x]): time.sleep(.005)
            for y in waiting + [x]:
                q = y.entry
                if q is None: continue
                settle(y)
            for d in out:
                if 'waits for' in d and 'goes on at step' not in d and ('status' in d or 'error' in d): d['goes on at step'] = n
        for y in s.values():
            if y.entry is not None: y.entry['never answered'] = True
    finally:
        for y in s.values(): y.c.cancel() if y.entry is not None else None; y.todo.put(None); y.join(10); y.c.close()
        look.close()
    return out


def show(record):
    """The record as text: one line per step."""
    t = []
    for e in record:
        a = e.get('error') and f'ERROR {e["code"]}: {e["error"]}' or (str(e['rows']) if 'rows' in e else e.get('status', 'no answer'))
        t.append(f'{e["step"]:>2}  {e["session"]:<8} {e["sql"]:<62} ' + (f'waits for {" and ".join(e["waits for"])}; at step {e.get("goes on at step")}: ' if 'waits for' in e else '') + a)
    return '\n'.join(t)


READ, ONE = 'SELECT balance FROM credits WHERE user_id = 2', ['first', 'second']; SET = lambda v: f'UPDATE credits SET balance = {v} WHERE user_id = 2'
def lost(begin, end): return [('first', begin), ('second', begin), ('first', READ), ('second', READ), ('first', SET(40)), ('second', SET(60)), ('first', 'COMMIT'), ('second', end), ('first', READ)]
SCRIPTS = {   # Karim has 90 credits; the first request costs 50, the second 30; right is 10
    'lost update, READ COMMITTED': lost('BEGIN ISOLATION LEVEL READ COMMITTED', 'COMMIT'),
    'lost update, REPEATABLE READ': lost('BEGIN ISOLATION LEVEL REPEATABLE READ', 'ROLLBACK'),
    'one statement each, READ COMMITTED': [('first', 'BEGIN'), ('second', 'BEGIN'), ('first', SET('balance - 50')), ('second', SET('balance - 30')), ('first', 'COMMIT'), ('second', 'COMMIT'), ('first', READ)],
    'SELECT FOR UPDATE, READ COMMITTED': [('first', 'BEGIN'), ('second', 'BEGIN'), ('first', READ + ' FOR UPDATE'), ('second', READ + ' FOR UPDATE'), ('first', SET(40)), ('first', 'COMMIT'), ('second', SET(10)), ('second', 'COMMIT'), ('first', READ)],
    'deadlock': [('first', 'BEGIN'), ('second', 'BEGIN'), ('first', 'UPDATE credits SET balance = balance - 1 WHERE user_id = 1'), ('second', 'UPDATE credits SET balance = balance - 1 WHERE user_id = 2'),
                 ('first', 'UPDATE credits SET balance = balance + 1 WHERE user_id = 2'), ('second', 'UPDATE credits SET balance = balance + 1 WHERE user_id = 1'), ('second', 'ROLLBACK'), ('first', 'COMMIT')]}

if __name__ == '__main__':
    out = {}
    with World('empty', 55450, '~/kb_data/db/review_work/world/two') as w:
        for name, script in SCRIPTS.items():
            again = []
            for k in range(3): w.run('UPDATE credits SET balance = 90 WHERE user_id = 2; UPDATE credits SET balance = 500 WHERE user_id = 1'); again.append(play(w, ONE, script))
            strip = lambda r: json.dumps(r).replace(' ', ''); import re; same = len({re.sub(r'(process|transaction)\d+', '', strip(r)) for r in again}) == 1
            assert same, name; out[name] = {'steps': again[0], 'balance at the end': w.one(READ)}; print('\n' + name + '\n' + show(again[0]) + f'\n    balance at the end: {out[name]["balance at the end"]}; three runs, the same record')
    w.remove(); json.dump(out, open(HERE + '/runs/sessions.json', 'w'), indent=1)
