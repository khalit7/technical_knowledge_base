"""The Advanced tab's examples (run_examples.py) once more, on the course's PostgreSQL 18.7. Writes ../inputs/examples.json and prints every result that changed.
Run: python rerun_18.py <an empty folder for the server> (needs psycopg and the course's dbw.py; port 55401; the server is removed at the end).
The timed measurements (keys, ALTER TABLE, lock queue, N+1) are not rerun: they stay PostgreSQL 16.2."""
import datetime, json, os, sqlite3, sys, types
H = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [H, H + '/..', H + '/../../../src/world']
sys.modules['pgserver'] = types.SimpleNamespace(__file__=H)   # pgc.py wants the old server's wheel; only its helpers are used here
from dbw import World
import pgc, run_examples as R
old = json.load(open(H + '/../inputs/examples.json')); w = World('blank', 55401, sys.argv[1])
try:
    pgc.URL = 'host=127.0.0.1 port=55401 user=postgres'; ver = pgc.load_base('chat').split()[0]; base = R.sqlite_base(); runs = {}
    for k, e in R.EX.items():
        runs[k] = {'pg': R.run_pg(e['pg'] or e['sql'])}
        if e['only'] != 'pg': runs[k]['sqlite_py'] = R.run_sqlite(base, e['sql'])
        for side in runs[k]:
            for a, b in zip(old['runs'][k][side], runs[k][side]):
                if {**a, 'sql': 0} != {**b, 'sql': 0}: print(k, side, '\n   was', str({**a, 'sql': 0})[:330], '\n   now', str({**b, 'sql': 0})[:330])
finally: w.remove()
pgc.save('examples.json', {'date': datetime.date.today().isoformat(), 'postgres': ver, 'python_sqlite': sqlite3.sqlite_version, 'runs': runs})
