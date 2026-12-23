"""Start, ask and stop a PostgreSQL 18.7 of your own on a copy of a template. Every lesson starts its servers through this file only.

  from dbw import World
  with World('pg_small', 55404, HERE) as w:            # copies the template into HERE/data, starts it, stops it at the end
      w.run('CREATE INDEX messages_chat ON messages (chat_id)')
      w.rows('SELECT COUNT(*) FROM messages')           # [(100000,)]
      w.explain('SELECT ... ')                          # the plan as text, as a reader sees it
      w.count('SELECT ... ')                            # {'rows', 'estimate', 'pages', 'table pages', 'index pages', 'nodes', ...}

HERE is a folder outside the repository (~/kb_data/db/lessons/l4). Templates: pg_small, pg_big, 'empty' (a new server with the five small tables) or 'blank' (no tables).
Ports: 55400 + the lesson's number; 55450 is the world's. A port in use is refused. A server listens on 127.0.0.1 and on a socket in its own folder.
`python dbw.py start pg_small 55404 FOLDER`, `python dbw.py stop FOLDER` and `python dbw.py psql FOLDER ["SQL"]` do the same from a shell.
Fixed settings are in SETTINGS and in every template's postgresql.conf. A lesson changes one with w.run("SET ...") or start(..., more={...}) and says so."""
import json, os, re, shutil, signal, socket, subprocess, sys, time
import psycopg
BASE = os.path.expanduser('~/kb_data/db'); BIN = BASE + '/env/bin'; TEMPLATES = BASE + '/world'; WORLD = os.path.dirname(os.path.abspath(__file__))
SETTINGS = {
    'jit': 'off', 'max_parallel_workers_per_gather': 0,          # one process per query: a plan of three lines stays three lines
    'autovacuum': 'off',                                         # nothing changes behind the lesson's back; lessons 10 and 11 turn it on
    'io_method': 'sync',                                         # 18's default is worker: three more processes, the same counts
    'shared_buffers': '128MB', 'work_mem': '4MB', 'effective_cache_size': '4GB', 'random_page_cost': 4, 'max_wal_size': '1GB',   # the defaults, written down
    'timezone': "'UTC'", 'log_timezone': "'UTC'", 'lc_messages': "'C'", 'max_connections': 50}


def tool(name, *a, ok=True, **k):
    r = subprocess.run([f'{BIN}/{name}', *map(str, a)], capture_output=True, text=True, **k)
    if ok and r.returncode: raise RuntimeError(f'{name}: {r.stderr or r.stdout}')
    return r


def port_free(port):
    with socket.socket() as s:
        s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        try: s.bind(('127.0.0.1', port)); return True
        except OSError: return False


def new_cluster(data):
    """An empty server folder with the course's settings. UTF-8, sorted by code point (C.UTF-8), page checksums on (18's default)."""
    tool('initdb', '-D', data, '-U', 'postgres', '-A', 'trust', '-E', 'UTF8', '--locale=C', '--locale-provider=builtin', '--builtin-locale=C.UTF-8')
    with open(data + '/postgresql.conf', 'a') as f: f.write('\n# ---- the databases course (dbw.py)\n' + ''.join(f'{k} = {v}\n' for k, v in SETTINGS.items()))


class World:
    def __init__(self, template, port, folder, more=None, fresh=True):
        """fresh=True copies the template (an old copy in this folder is replaced); fresh=False goes on with the folder as it is."""
        self.folder = os.path.abspath(os.path.expanduser(folder)); self.data = self.folder + '/data'; self.port = int(port); self.template = template; self.db = 'chat'; self._conn = None
        if self.folder.startswith(os.path.realpath(TEMPLATES) + '/pg_'): raise SystemExit('never start a template itself: give a folder of your own')
        if self.folder.startswith(WORLD.split('/technical_knowledge_base/')[0] + '/'): raise SystemExit('server folders stay outside the repository')
        if len(f'{self.folder}/.s.PGSQL.{self.port}') > 100: raise SystemExit('folder name too long for a socket')
        if self.pid(): raise SystemExit(f'a server already runs in {self.folder}: stop it first')
        if not port_free(self.port): raise SystemExit(f'port {self.port} is in use')
        os.makedirs(self.folder, exist_ok=True)
        if fresh:
            if os.path.exists(self.data):
                if not os.path.exists(self.data + '/PG_VERSION') and os.listdir(self.data): raise SystemExit(self.data + ' is not a server folder')
                shutil.rmtree(self.data)
            if template in ('empty', 'blank'): new_cluster(self.data)
            else: subprocess.run(['cp', '-a', f'{TEMPLATES}/{template}', self.data], check=True)
        self.start(more)
        if fresh and template in ('empty', 'blank'):
            with psycopg.connect(self.dsn('postgres'), autocommit=True) as c: c.execute('CREATE DATABASE chat')
            if template == 'empty': self.run(open(WORLD + '/small.sql').read()); self.run('ANALYZE')

    # ---- start and stop
    def dsn(self, db=None): return f'host=127.0.0.1 port={self.port} user=postgres dbname={db or self.db}'
    def pid(self):
        """The postmaster's process id from this folder's postmaster.pid, only if that process really works in this folder."""
        try: p = int(open(self.data + '/postmaster.pid').readline())
        except (OSError, ValueError): return None
        try: return p if os.path.realpath(f'/proc/{p}/cwd') == os.path.realpath(self.data) else None
        except OSError: return None
    def start(self, more=None):
        o = f"-p {self.port} -k {self.folder} -h 127.0.0.1" + ''.join(f' -c {k}={v}' for k, v in (more or {}).items())
        r = tool('pg_ctl', '-D', self.data, '-o', o, '-l', self.folder + '/log', '-w', '-t', '120', 'start', ok=False)
        if r.returncode: raise RuntimeError(r.stdout + r.stderr + open(self.folder + '/log').read()[-1500:])
        return self
    def stop(self):
        self.close()
        if self.pid(): tool('pg_ctl', '-D', self.data, '-m', 'fast', '-w', 'stop')
    def children(self):
        p = self.pid(); return [int(x) for x in open(f'/proc/{p}/task/{p}/children').read().split()] if p else []
    def kill_hard(self):
        """SIGKILL to this folder's own postmaster (checked by its working directory); waits until its children have gone too."""
        p, kids = self.pid(), self.children()
        if not p: raise RuntimeError('no server of this folder is running')
        os.kill(p, signal.SIGKILL); end = time.time() + 20
        while any(os.path.exists(f'/proc/{k}') for k in [p] + kids):
            if time.time() > end: raise RuntimeError('children still alive')
            time.sleep(.01)
        self._conn = None; return p
    def remove(self): self.stop(); shutil.rmtree(self.data, ignore_errors=True)
    def __enter__(self): return self
    def __exit__(self, *a): self.stop()
    def log(self): return open(self.folder + '/log').read()

    # ---- ask
    def connect(self, **k): return psycopg.connect(self.dsn(), autocommit=True, **k)
    @property
    def conn(self):
        if self._conn is None or self._conn.closed: self._conn = self.connect()
        return self._conn
    def close(self):
        if self._conn is not None: self._conn.close(); self._conn = None
    def run(self, sql):
        """One or more statements without parameters; returns the last command's tag."""
        with self.conn.cursor() as c: c.execute(sql); return c.statusmessage
    def rows(self, sql, args=None):
        with self.conn.cursor() as c: c.execute(sql, args); return c.fetchall()
    def one(self, sql, args=None): r = self.rows(sql, args); return r[0][0] if r else None
    def psql(self, sql, *flags):
        """What a terminal shows: psql's own output, errors included."""
        r = subprocess.run([f'{BIN}/psql', '-X', '-h', '127.0.0.1', '-p', str(self.port), '-U', 'postgres', '-v', 'VERBOSITY=default', *flags, '-d', self.db], input=sql, capture_output=True, text=True); return r.stdout + r.stderr
    def record(self, script):
        """Runs a script statement by statement like the page's box; the list goes to DBW.sqlBox as `pg`."""
        out = []
        with self.connect() as c:
            for s in split(script):
                try:
                    k = c.execute(s); r = {'sql': s, 'status': k.statusmessage}
                    if k.description: rows = [[plain(v) for v in row] for row in k.fetchall()]; r.update(cols=[d.name for d in k.description], rows=rows[:200], n=len(rows))
                except psycopg.Error as e: r = {'sql': s, 'error': e.diag.message_primary, 'code': e.sqlstate}
                out.append(r)
        return out

    # ---- plans and pages
    def explain(self, sql, options='ANALYZE, TIMING OFF, SUMMARY OFF'):
        """The plan as text. 18 prints the Buffers line with ANALYZE by itself; COSTS OFF hides the estimates."""
        self.rows('EXPLAIN ' + sql)                              # planned once before: fewer catalog pages in the last lines ("Planning: Buffers"; not always none)
        return '\n'.join(r[0] for r in self.rows(f'EXPLAIN ({options}) {sql}'))
    def explain_json(self, sql):
        """A SELECT runs twice and the second is reported: the first one in a session also looks up a few catalog pages."""
        if re.match(r'\s*SELECT\b', sql, re.I): self.rows('EXPLAIN (ANALYZE) ' + sql)
        return self.rows('EXPLAIN (ANALYZE, BUFFERS, TIMING OFF, FORMAT JSON) ' + sql)[0][0][0]
    def count(self, sql):
        """Counts of one run. pages = page visits of the whole query, found in memory or not (hit + read): the same page visited twice counts twice."""
        top = self.explain_json(sql)['Plan']; nodes = []
        def walk(n):
            nodes.append(n)
            for k in n.get('Plans', []): walk(k)
        walk(top); pages = lambda n: n.get('Shared Hit Blocks', 0) + n.get('Shared Read Blocks', 0)
        own = lambda n: pages(n) - sum(pages(k) for k in n.get('Plans', []))
        index = sum(own(n) for n in nodes if n['Node Type'] == 'Bitmap Index Scan')
        return {'rows': int(top['Actual Rows'] * top['Actual Loops']), 'estimate': top['Plan Rows'], 'cost': top['Total Cost'], 'pages': pages(top), 'bitmap index pages': index,
                'nodes': [n['Node Type'] + (' on ' + (n.get('Index Name') or n['Relation Name']) if n.get('Index Name') or n.get('Relation Name') else '') for n in nodes],
                'removed by filter': sum(n.get('Rows Removed by Filter', 0) for n in nodes), 'heap fetches': sum(n.get('Heap Fetches', 0) for n in nodes),
                'spilled pages': top.get('Temp Written Blocks', 0)}
    def size(self, name):
        """A table or index: rows (the planner's count), pages of 8 KB, bytes."""
        r = self.rows("SELECT reltuples::bigint, pg_relation_size(oid) FROM pg_class WHERE oid = %s::regclass", [name])[0]; return {'rows': r[0], 'pages': r[1] // 8192, 'bytes': r[1]}
    def btree(self, index):
        """The B-tree's height as pages read from the root to a leaf, and its pages per level (extension pageinspect)."""
        self.run('CREATE EXTENSION IF NOT EXISTS pageinspect'); level = self.one('SELECT level FROM bt_metap(%s)', [index]); n = self.size(index)['pages']
        per = dict(self.rows("SELECT btpo_level::int, COUNT(*) FROM bt_multi_page_stats(%s, 1, %s) WHERE type <> 'd' GROUP BY 1", [index, n - 1]))
        return {'levels': int(level) + 1, 'pages per level, root first': [per[k] for k in sorted(per, reverse=True)]}
    def pages_of(self, sql):
        """The page numbers of the rows a query returns (it must select ctid first)."""
        return sorted({int(str(r[0]).strip('()').split(',')[0]) for r in self.rows(sql)})


def split(script):
    """Statements of a script; a semicolon inside quotes or after -- does not end one."""
    return [s for s in (m.group(0).strip() for m in re.finditer(r"(?:'(?:[^']|'')*'|--[^\n]*|[^;])+", script)) if re.sub(r'--[^\n]*', '', s).strip()]


def plain(v):
    """A value as the page's SQLite would return it, so that two results can be compared."""
    import datetime, decimal
    if isinstance(v, decimal.Decimal): return int(v) if v == int(v) else float(v)
    if isinstance(v, datetime.datetime): return v.strftime('%Y-%m-%d %H:%M:%S')
    if isinstance(v, datetime.date): return v.isoformat()
    return v if v is None or isinstance(v, (int, float, str)) else str(v)


if __name__ == '__main__':
    a = sys.argv[1:]
    def old(folder):
        w = World.__new__(World); w.folder = os.path.abspath(os.path.expanduser(folder)); w.data = w.folder + '/data'; w.db = 'chat'; w._conn = None
        try: w.port = int(open(w.data + '/postmaster.pid').read().split('\n')[3])
        except (OSError, IndexError): w.port = 0
        return w
    if a[:1] == ['start'] and len(a) == 4: w = World(a[1], a[2], a[3]); print(f'running: psql -h 127.0.0.1 -p {w.port} -U postgres chat')
    elif a[:1] == ['stop'] and len(a) == 2: old(a[1]).stop(); print('stopped')
    elif a[:1] == ['psql'] and len(a) in (2, 3):
        w = old(a[1])
        if not w.pid(): sys.exit('no server runs in this folder')
        if len(a) == 3: print(w.psql(a[2]), end='')
        else: os.execv(BIN + '/psql', ['psql', '-X', '-h', '127.0.0.1', '-p', str(w.port), '-U', 'postgres', 'chat'])
    else: print(__doc__)
