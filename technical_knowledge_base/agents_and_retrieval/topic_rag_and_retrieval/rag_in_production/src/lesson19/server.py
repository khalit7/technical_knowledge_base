"""A PostgreSQL 18.7 with pgvector 1.0.0 of this lesson's own: a new, empty server in ~/kb_data/rag/l19/pg on 127.0.0.1:55619, stopped at the end.
The programs are the ones the databases course built (~/kb_data/db/env, pgvector 1.0.0 beside it); they are only read. No container: this account may not use Docker."""
import atexit, os, shutil, subprocess, sys
H = os.path.expanduser('~/kb_data/rag/l19'); sys.path.append(H + '/site')
import psycopg
B = os.path.expanduser('~/kb_data/db/env/bin/'); X = os.path.expanduser('~/kb_data/db/pgvector100') + os.path.expanduser('~/kb_data/db/env'); DATA = H + '/pg'; PORT = 55619
def dsn(user='postgres', db='rag'): return f'host=127.0.0.1 port={PORT} user={user} dbname={db}'
def connect(user='postgres', db='rag', **k): return psycopg.connect(dsn(user, db), autocommit=True, **k)
def run(*a): r = subprocess.run(a, capture_output=True, text=True); assert not r.returncode, (a, r.stderr, r.stdout); return r.stdout
def start(more=()):
    if os.path.exists(DATA + '/postmaster.pid'): raise SystemExit('a server already runs in ' + DATA)
    if os.path.exists(DATA): shutil.rmtree(DATA)
    run(B + 'initdb', '-D', DATA, '-U', 'postgres', '-A', 'trust', '-E', 'UTF8', '--locale=C')
    S = {'port': PORT, 'listen_addresses': "'127.0.0.1'", 'unix_socket_directories': "''", 'extension_control_path': f"'{X}/share:$system'", 'dynamic_library_path': f"'{X}/lib:$libdir'", 'autovacuum': 'off', 'jit': 'off', 'max_parallel_workers_per_gather': 0, **dict(more)}
    open(DATA + '/postgresql.conf', 'a').write(''.join(f'\n{k} = {v}' for k, v in S.items()) + '\n')
    run(B + 'pg_ctl', '-D', DATA, '-w', '-l', H + '/pg.log', 'start'); atexit.register(stop)
    with connect(db='postgres') as c: c.execute('CREATE DATABASE rag')
    with connect() as c:
        c.execute('CREATE EXTENSION vector'); v = [c.execute('SHOW server_version').fetchone()[0], c.execute("SELECT extversion FROM pg_extension WHERE extname = 'vector'").fetchone()[0]]
    assert v[0].startswith('18.7') and v[1] == '1.0.0', v; return v
def stop():
    if os.path.exists(DATA + '/postmaster.pid'): run(B + 'pg_ctl', '-D', DATA, '-m', 'fast', '-w', 'stop')
