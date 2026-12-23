"""The runs of lesson 11, on PostgreSQL 18.7 and PgBouncer 1.26.2: python -B measure.py [names] writes l11.json (all of them: about 3 minutes).
  pitr       an archive, a base backup, a standby, the wrong DELETE at 14:02, the restore, the rows copied back
  failover   bytes behind; a frozen sender, 500 commits, the primary killed, the standby promoted, both alive, pg_rewind
  slots      one process per connection; the refused connection; the pool with and without the model call inside
  bouncer    1,000 clients on 20 server connections; the setting that leaks
  limits     the four time limits: the error, the SQLSTATE, whether the connection is still there
  agent      a role of its own for an AI agent        problem   the exercise at the end        watch   the numbers of a healthy server
  extra      runs added after the first review (see its docstring)        short      the log ends before the target
All servers run on this one machine, on 127.0.0.1: primary 55411, standby 55431, restored copy 55432, PgBouncer 55433. Folders: L11_FOLDER (default ~/kb_data/db/lesson11),
deleted at the end. Servers are stopped by the process id of their own folder. The commands in the .sh, .conf, .ini and .sql files are the ones on the page; /backup, /restored,
/standby and /tmp/lost.csv stand for folders inside L11_FOLDER and are replaced before a command runs and in its output.
The clock: `pitr` needs a DELETE at 14:02. With --hour it waits for the next full hour of real time and runs the servers in the whole-hour time zone where that is 14:00.
Without it (for trying out) the zone has odd minutes."""
import datetime, json, os, re, shutil, signal, subprocess, sys, threading, time
H = os.path.dirname(os.path.abspath(__file__)); WD = os.path.abspath(H + '/../../../src/world'); sys.path.insert(0, WD); sys.dont_write_bytecode = True
import psycopg
from dbw import World, BIN, TEMPLATES, port_free
F = os.path.expanduser(os.environ.get('L11_FOLDER', '~/kb_data/db/lesson11')); OUT = {}; OLD = "chat_id IN (SELECT id FROM chats WHERE started_at < '2025-06-01')"
PORT, STAND, REST, BOUNCE = (int(os.environ.get('L11_PORT', 55411)) + d for d in (0, 20, 21, 22)); BNC = os.path.expanduser('~/kb_data/db/pgbouncer/bin/pgbouncer')
REAL = [('/backup', F + '/backup'), ('/restored', F + '/rest/data'), ('/standby', F + '/stand/data'), ('/tmp/lost.csv', F + '/lost.csv')]
real = lambda s: re.sub(r'(?<![\w/])(/backup|/restored|/standby|/tmp/lost\.csv)', lambda m: dict(REAL)[m.group(1)], s).replace('55411', str(PORT)).replace('55432', str(REST)).replace('55433', str(BOUNCE))
def tidy(s):
    for a, b in REAL: s = s.replace(b + '.log', a + '.log').replace(b, a)
    return s.replace(F, '').rstrip()
rd = lambda n: open(f'{H}/{n}').read()
ENV = dict(os.environ, PATH=BIN + ':' + os.environ['PATH'], PGHOST='127.0.0.1')
def sh(text):
    r = subprocess.run(['bash', '-c', real(text)], capture_output=True, text=True, env=ENV)
    if r.returncode: raise RuntimeError(text + '\n' + r.stdout + r.stderr)
    return tidy(re.sub(r'^.*\r(?=[^\n])', '', r.stdout + r.stderr, flags=re.M))


class Srv(World):
    """A server whose folder already exists (F/<name>/data)."""
    def __init__(self, name, port, start=True): self.folder = f'{F}/{name}'; self.data = self.folder + '/data'; self.port = port; self.db = 'chat'; self._conn = None; ALL.append(self); start and self.start()
    def conf(self, text): open(self.data + '/postgresql.conf', 'a').write('\n' + real(text) + '\n')
    def until(self, sql, want=True, secs=60):
        end = time.time() + secs
        while True:
            try:
                v = self.one(sql)
                if v == want: return
            except psycopg.Error: self._conn = None; v = 'no answer'
            if time.time() > end: raise RuntimeError(f'{sql}: {v}')
            time.sleep(.01)
ALL = []
def fresh(name, port, template='pg_small', extra=''):
    d = f'{F}/{name}'; assert port_free(port), port; shutil.rmtree(d, ignore_errors=True); os.makedirs(d); subprocess.run(['cp', '-a', f'{TEMPLATES}/{template}', d + '/data'], check=True)
    s = Srv(name, port, start=False); s.conf(f"unix_socket_directories = '{d}'\nport = {port}\nmax_connections = 100\n" + extra); s.start()
    s.run("CREATE INDEX messages_chat_id ON messages (chat_id); CREATE INDEX messages_reply_to ON messages (reply_to); CREATE ROLE app LOGIN; GRANT SELECT, INSERT, UPDATE, DELETE ON ALL TABLES IN SCHEMA public TO app; UPDATE credits SET balance = 90 WHERE user_id = 2; CHECKPOINT")
    return s
def standby(p):
    os.makedirs(F + '/stand', exist_ok=True); shutil.rmtree(F + '/stand/data', ignore_errors=True); assert port_free(STAND); out = sh(rd('standby.sh')); r = Srv('stand', STAND, start=False); r.conf(f"unix_socket_directories = '{F}/stand'\nport = {STAND}"); r.start()
    p.until("SELECT count(*) FROM pg_stat_replication WHERE state = 'streaming'", 1); return r, out
def caught_up(p, r): x = p.one('SELECT pg_current_wal_flush_lsn()::text'); r.until(f"SELECT pg_last_wal_replay_lsn() >= '{x}'::pg_lsn")
N = 'SELECT count(*) FROM messages'; TOP = 'SELECT max(id) FROM messages'
ADD = "INSERT INTO messages (id, chat_id, sender, body, sent_at) SELECT max(id) + 1, %s, 'user', %s, now() FROM messages"
def write(s, n, text, gap=0.):
    chats = [c for c, in s.rows("SELECT id FROM chats WHERE started_at >= '2026-01-01' ORDER BY id LIMIT 97")]
    for i in range(n):
        s.conn.execute(ADD, [chats[i % 97], text]); gap and time.sleep(gap)
def stop_all():
    for s in reversed(ALL):
        try: s.stop()
        except Exception as e: print('stop:', e)
    ALL.clear()
    for n in ('prim', 'stand', 'rest', 'backup', 'small'): shutil.rmtree(f'{F}/{n}', ignore_errors=True)


def pitr():
    if '--hour' in sys.argv:
        t = datetime.datetime.now(datetime.timezone.utc); nx = (t + datetime.timedelta(minutes=59, seconds=45)).replace(minute=0, second=0, microsecond=0); off = 14 - nx.hour; off = off - 24 if off > 12 else off   # local = UTC + off
        zone = f"Etc/GMT{'-' if off > 0 else '+'}{abs(off)}" if off else 'UTC'; suffix = f'{off:+03d}'; ready = nx.timestamp() - 25; print('waiting', round(ready - time.time()), 's; zone', zone, flush=True); time.sleep(max(0, ready - time.time())); two = nx.timestamp() + 120
    else:
        two = (time.time() + 45) // 60 * 60 + 60.; off = 14 * 3600 + 120 - int(two) % 86400; off = (off + 43200) % 86400 - 43200; sg = '-' if off > 0 else '+'; a = abs(off); zone = f'<XX>{sg}{a // 3600}:{a // 60 % 60:02d}'; suffix = f"{'+' if off >= 0 else '-'}{a // 3600:02d}:{a // 60 % 60:02d}"
    o = OUT['pitr'] = {'zone': zone}; os.makedirs(F + '/backup/log')
    p = fresh('prim', PORT, extra=f"timezone = '{zone}'\nlog_timezone = '{zone}'\n" + rd('archive.conf')); clock = lambda: p.one("SELECT to_char(clock_timestamp(), 'HH24:MI:SS')"); r, _ = standby(p); t0 = clock()
    o['messages at the backup'] = p.one(N); t = time.time(); o['backup.sh'] = sh(rd('backup.sh')); o['backup'] = {'from': t0, 'to': clock(), 'secs': round(time.time() - t, 2), 'bytes': sum(os.path.getsize(os.path.join(a, f)) for a, _, fs in os.walk(F + '/backup/base') for f in fs), 'label': open(F + '/backup/base/backup_label').read().split('\n')[:2]}
    left = two - time.time() - 4; write(p, 300, 'written after the backup', left / 330); good = p.one(N); o['before'] = {'primary': good}; caught_up(p, r); o['before']['standby'] = r.one(N); o['before of user 591'] = p.one(f"SELECT count(*) FROM messages WHERE chat_id IN (SELECT id FROM chats WHERE started_at < '2025-06-01' AND user_id = 591)"); o['users touched'] = p.one(f"SELECT count(DISTINCT user_id) FROM chats WHERE id IN (SELECT chat_id FROM messages WHERE {OLD})"); keep = p.rows('SELECT * FROM messages')
    time.sleep(max(0, two - time.time())); t = time.time(); c = p.connect(); cur = c.execute('BEGIN'); cur = c.execute(rd('wrong.sql')); o['wrong.sql'] = cur.statusmessage; xid = c.execute('SELECT pg_current_xact_id()::text').fetchone()[0]; c.execute('COMMIT'); c.close(); o['DELETE secs'] = round(time.time() - t, 2); o['xid'] = xid; o['DELETE done at'] = clock()
    caught_up(p, r); o['after'] = {'primary': p.one(N), 'standby': r.one(N), 'the standby had it after, s': round(time.time() - t, 2)}
    write(p, 40, 'written after the DELETE', .05); o['now'] = p.one(N); o['log not archived yet'] = p.one("SELECT last_archived_wal FROM pg_stat_archiver"); cur_seg = p.one('SELECT pg_walfile_name(pg_current_wal_lsn())'); o['current log file'] = cur_seg; p.rows('SELECT pg_switch_wal()'); p.until(f"SELECT last_archived_wal >= '{cur_seg}' FROM pg_stat_archiver")
    o['archive'] = sorted(os.listdir(F + '/backup/log')); o['archiver'] = p.psql('SELECT archived_count, failed_count, last_archived_wal FROM pg_stat_archiver;')
    w = subprocess.run([BIN + '/pg_waldump', '--rmgr=Transaction', '-p', F + '/backup/log', o['archive'][-1] if xid else ''], capture_output=True, text=True, env=dict(os.environ, TZ='Etc/UTC')); o['waldump'] = [l for l in w.stdout.split('\n') if f'tx: {xid:>10}' in l or re.search(rf'tx:\s+{xid},', l)]
    # the restore, with the page's own commands
    day = p.one("SELECT to_char(now(), 'YYYY-MM-DD')"); target = f'{day} 14:01:59{suffix}'; o['target'] = target; os.makedirs(F + '/rest'); t = time.time(); sh(rd('restore_1.sh'))
    # first without recovery.signal, on a copy of its own
    os.makedirs(F + '/small', exist_ok=True); shutil.copytree(F + '/backup/base', F + '/small/data'); q = Srv('small', REST, start=False); q.conf(rd('restore_2.sh').split("END'\n")[1].split('END\n')[0].replace('@@TARGET@@', target)); q.start(); o['without recovery.signal'] = {'count': q.one(N), 'in recovery': q.one('SELECT pg_is_in_recovery()')}; q.stop(); shutil.rmtree(F + '/small')
    t = time.time(); shutil.rmtree(F + '/rest/data'); sh(rd('restore_1.sh')); sh(rd('restore_2.sh').replace('@@TARGET@@', target)); a = sh(rd('restore_3.sh')); q = Srv('rest', REST, start=False); q.until("SELECT pg_get_wal_replay_pause_state() = 'paused'"); o['restore secs'] = round(time.time() - t, 2); o['restore_3.sh'] = a.split('\n')[-1]
    log = open(F + '/rest/data.log').read(); o['log'] = tidy(re.sub(r' \[\d+\]', '', log)); q.until('SELECT pg_is_in_recovery()'); o['restored'] = q.one(N); o['restored state'] = q.psql('SELECT pg_is_in_recovery(), pg_get_wal_replay_pause_state();'); o['restored refuses'] = q.psql("DELETE FROM messages WHERE id = 1;").strip(); assert sorted(q.rows('SELECT * FROM messages')) == sorted(keep); o['restored equals 14:01:59'] = True
    o['copy_back.sh'] = sh(rd('copy_back.sh')); o['at the end'] = p.one(N); u591 = {x for x, in q.rows("SELECT id FROM chats WHERE started_at < '2025-06-01' AND user_id = 591")}; have = set(p.rows('SELECT * FROM messages')); want = {m for m in keep if m[1] not in u591}
    assert want <= have and len(have - want) == 40 and all(m[4] == 'written after the DELETE' for m in have - want); o['live = what should be'] = True; caught_up(p, r); o['standby at the end'] = r.one(N)
    q.rows('SELECT pg_wal_replay_resume()'); q.until('SELECT pg_is_in_recovery()', False); o['after resume'] = {'in recovery': False, 'timeline': q.one('SELECT timeline_id FROM pg_control_checkpoint()'), 'file': q.one('SELECT pg_walfile_name(pg_current_wal_lsn())')}
    stop_all()


def failover():
    o = OUT['failover'] = {}; p = fresh('prim', PORT, extra="wal_keep_size = '1GB'"); o['standby.sh'] = 'no output'; r, out = standby(p); assert not out, out; o['signal'] = os.path.exists(F + '/stand/data/standby.signal'); p.run('UPDATE credits SET balance = balance WHERE user_id = 1'); caught_up(p, r); time.sleep(.3)
    o['quiet'] = p.psql(rd('behind.sql')); o['standby says'] = r.psql('SELECT pg_is_in_recovery(); INSERT INTO models VALUES (4, \'tiny\', 1);', '-A', '-t'); time.sleep(5); o['quiet for 5 s'] = [float(x) for x in r.rows("SELECT extract(epoch FROM now() - pg_last_xact_replay_timestamp()), pg_wal_lsn_diff(pg_last_wal_receive_lsn(), pg_last_wal_replay_lsn())")[0]]
    # busy: 8 programs that insert, one commit each
    go = [True]; done = [0] * 8; base = p.one(TOP)
    def prog(k):
        c = p.connect(); i = 0
        while go[0]: i += 1; c.execute("INSERT INTO messages (id, chat_id, sender, body, sent_at) VALUES (%s, 5000, 'user', 'busy', now())", [base + 1 + k + 8 * i]); done[k] = i
        c.close()
    T = [threading.Thread(target=prog, args=(k,)) for k in range(8)]; [t.start() for t in T]; time.sleep(.5); b = []; look = p.connect()
    for _ in range(300): b.append(look.execute("SELECT pg_wal_lsn_diff(pg_current_wal_lsn(), replay_lsn)::int, extract(epoch FROM replay_lag)::float, pg_wal_lsn_diff(pg_current_wal_lsn(), flush_lsn)::int FROM pg_stat_replication").fetchone()); time.sleep(.01)
    go[0] = False; [t.join() for t in T]; by = sorted(x[0] for x in b); fl = sorted(x[2] for x in b); lg = sorted(x[1] or 0 for x in b); o['busy'] = {'samples': 300, 'median bytes': by[150], 'max bytes': by[-1], 'not received, median': fl[150], 'not received, max': fl[-1], 'median replay_lag ms': round(lg[150] * 1000, 2), 'commits': sum(done)}
    caught_up(p, r); p.run("DELETE FROM messages WHERE body = 'busy'"); caught_up(p, r); o['start'] = {'primary': p.one(N), 'standby': r.one(N)}
    # forced order: the sender process is frozen, as if the network had stopped
    snd = p.one('SELECT pid FROM pg_stat_replication'); assert snd in p.children(); os.kill(snd, signal.SIGSTOP); write(p, 500, 'answered, not sent'); o['behind before the kill'] = p.psql(rd('behind.sql')); o['bytes'] = int(p.one('SELECT pg_wal_lsn_diff(pg_current_wal_flush_lsn(), flush_lsn) FROM pg_stat_replication')); o['before the kill'] = {'primary': p.one(N), 'standby': r.one(N)}
    pm, kids = p.pid(), p.children(); os.kill(pm, signal.SIGKILL); os.kill(snd, signal.SIGKILL); p._conn = None
    while any(os.path.exists(f'/proc/{k}') for k in [pm] + kids): time.sleep(.01)
    t = time.time(); o['promote'] = r.psql('SELECT pg_promote();'); o['promote secs'] = round(time.time() - t, 2); r.until('SELECT pg_is_in_recovery()', False); o['after'] = {'new primary': r.one(N)}
    # the old one comes back, and nobody told it
    p.start(); o['after']['old primary'] = p.one(N); K = 'UPDATE credits SET balance = balance - %d WHERE user_id = 2 RETURNING balance'; o['karim'] = {'before': [p.one('SELECT balance FROM credits WHERE user_id = 2'), r.one('SELECT balance FROM credits WHERE user_id = 2')], 'old primary, charge 50': p.one(K % 50), 'new primary, charge 30': r.one(K % 30)}
    o['a connection string with both'] = psycopg.connect(f'host=127.0.0.1,127.0.0.1 port={PORT},{STAND} user=postgres dbname=chat target_session_attrs=read-write').info.port - PORT
    p.stop(); x = subprocess.run([BIN + '/pg_rewind', '-D', p.data, f'--source-server=host=127.0.0.1 port={STAND} user=postgres dbname=postgres', '-R', '-P'], capture_output=True, text=True); assert x.returncode == 0, x.stderr; o['pg_rewind'] = tidy(re.sub(r'.*\r', '', x.stdout + x.stderr)); p.conf(f"unix_socket_directories = '{p.folder}'\nport = {PORT}"); p.start(); r.until("SELECT count(*) FROM pg_stat_replication WHERE state = 'streaming'", 1); caught_up(r, p)
    o['old primary after pg_rewind'] = {'messages': p.one(N), 'karim': p.one('SELECT balance FROM credits WHERE user_id = 2'), 'in recovery': p.one('SELECT pg_is_in_recovery()')}
    o['string, after'] = psycopg.connect(f'host=127.0.0.1,127.0.0.1 port={PORT},{STAND} user=postgres dbname=chat target_session_attrs=read-write').info.port - PORT
    # synchronous: the only standby is gone
    r.run("ALTER SYSTEM SET synchronous_standby_names = '*'"); r.rows('SELECT pg_reload_conf()'); caught_up(r, p); time.sleep(.3); r.close(); write(r, 5, 'both have it'); a = [r.one(N), p.one(N)]; p.stop(); c = r.connect(application_name='waiting'); th = threading.Thread(target=lambda: sync.append(tryit(c, "UPDATE credits SET balance = balance + 1 WHERE user_id = 2"))); sync = []; th.start(); time.sleep(3)
    o['synchronous'] = {'right after the answer, both': a, 'standby away, after 3 s': r.rows("SELECT state, wait_event FROM pg_stat_activity WHERE application_name = 'waiting'")[0]}; r2 = r.connect(); r2.execute("SELECT pg_cancel_backend(pid) FROM pg_stat_activity WHERE application_name = 'waiting'"); th.join(); o['synchronous']['cancelled'] = sync[0]; r2.execute("ALTER SYSTEM RESET synchronous_standby_names"); r2.execute('SELECT pg_reload_conf()'); r2.close(); c.close(); stop_all()


def tryit(c, sql):
    seen = []; c.add_notice_handler(lambda d: seen.append(f'{d.severity}: {d.message_primary} {d.message_detail or ""}'.strip()))
    try: k = c.execute(sql); return {'status': k.statusmessage, 'notice': seen}
    except psycopg.Error as e: return {'error': (e.diag.severity or '') + ': ' + (e.diag.message_primary or str(e)).strip(), 'code': e.sqlstate, 'class': type(e).__name__, 'connection': 'closed' if c.closed else 'open'}


def slots():
    o = OUT['slots'] = {}; p = fresh('prim', PORT); app = f'host=127.0.0.1 port={PORT} dbname=chat user=app'; p.close(); time.sleep(.2); a = len(p.children()); cs = [psycopg.connect(app) for _ in range(40)]; o['processes'] = {'before': a, 'with 40 connections': len(p.children())}
    try:
        while True: cs.append(psycopg.connect(app))
    except psycopg.Error as e: o['app got'] = len(cs); o['refused'] = str(e).strip().split('FATAL:')[-1].strip()
    more = [p.connect() for _ in range(3)]
    try: p.connect()
    except psycopg.Error as e: o['superusers got'] = 3; o['refused, all'] = str(e).strip().split('FATAL:')[-1].strip()
    [c.close() for c in cs + more]; p.until("SELECT count(*) FROM pg_stat_activity WHERE usename = 'app'", 0)
    # the pool: 30 requests, 3 per second, the model needs 5 s
    src = rd('pool.py').replace('port=55411', f'port={PORT}'); o['runs'] = {}; chats = [c for c, in p.rows("SELECT id FROM chats WHERE started_at >= '2026-01-01' ORDER BY id LIMIT 30")]
    for way in ('keeps_it', 'gives_it_back'):
        g = {}; exec(src, g); pool = g['pool']; wait = [0]; lock = threading.Lock(); get0 = pool.get; held = [0]; top = [0]; waits = []; start = p.one(TOP) + 1
        def get():
            t = time.time()
            with lock: wait[0] += 1
            c = get0()
            with lock: wait[0] -= 1; held[0] += 1; top[0] = max(top[0], held[0]); waits.append(time.time() - t)
            return c
        put0 = pool.put
        def put(c):
            with lock: held[0] -= 1
            put0(c)
        pool.get, pool.put = get, put; look = p.connect(); rows = []; ends = []; t0 = time.time()
        def one(k):
            time.sleep(k / 3); t = time.time(); g[way](start + k, chats[k]); ends.append((k, round(t - t0, 2), round(time.time() - t, 2)))
        T = [threading.Thread(target=one, args=(k,)) for k in range(30)]; [t.start() for t in T]
        for s in range(1, 25):
            time.sleep(max(0, t0 + s - .1 - time.time())); st = dict(look.execute(rd('states.sql')).fetchall()); rows.append({'second': s, 'open transactions, idle': st.get('idle in transaction', 0), 'working': st.get('active', 0), 'free': st.get('idle', 0), 'waiting': wait[0], 'answered': len(ends)})
            if s == 7 and way == 'keeps_it': o['states.sql at second 7'] = p.psql(rd('states.sql')); 
            if len(ends) == 30: break
        [t.join() for t in T]; ends.sort(); took = sorted(e[2] for e in ends); o['runs'][way] = {'seconds': rows, 'most connections in use': top[0], 'took': {'first': ends[0][2], 'last': ends[-1][2], 'median': took[15], 'max': took[-1]}, 'requests': ends, 'waited for a connection, ms, median and max': [round(1000 * sorted(waits)[len(waits) // 2], 2), round(1000 * max(waits), 1)]}
        look.close()
        while not pool.empty(): get0().close()
    # how long a request really uses a connection in the good version
    c = psycopg.connect(app); q = []
    for k in range(200):
        t = time.time(); c.execute(g['READ'], [chats[k % 30]]).fetchall(); c.commit(); a = time.time() - t; t = time.time(); c.execute(g['WRITE'], [start + 100 + k, chats[k % 30], 'x']); c.commit(); q.append(a + time.time() - t)
    o['ms of connection per request, median'] = round(1000 * sorted(q)[100], 2); c.close(); stop_all()


def bouncer():
    o = OUT['bouncer'] = {}; p = fresh('prim', PORT); B = F + '/bouncer'; shutil.rmtree(B, ignore_errors=True); os.makedirs(B); ini = real(rd('pgbouncer.ini')) + f'unix_socket_dir = {B}\npidfile = {B}/pid\nlogfile = {B}/log\nadmin_users = postgres\n'; open(B + '/pgbouncer.ini', 'w').write(ini); open(B + '/users.txt', 'w').write('"app" ""\n"postgres" ""\n'); assert port_free(BOUNCE)
    def up(size):
        open(B + '/pgbouncer.ini', 'w').write(ini.replace('default_pool_size = 20', f'default_pool_size = {size}')); x = subprocess.Popen([BNC, 'pgbouncer.ini'], cwd=B, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        while port_free(BOUNCE): time.sleep(.02)
        return x
    x = up(20); d = f'host=127.0.0.1 port={BOUNCE} dbname=chat user=app'; app = "SELECT count(*) FROM pg_stat_activity WHERE usename = 'app'"
    try:
        cs = [psycopg.connect(d) for _ in range(1000)]; o['clients connected'] = len(cs); o['server connections, nobody asks'] = p.one(app); most = [0]; go = [True]; ok = []; look = p.connect()
        def watch():
            while go[0]: most[0] = max(most[0], look.execute(app).fetchone()[0]); time.sleep(.003)
        W = threading.Thread(target=watch); W.start(); t = time.time()
        def ask(c): c.execute('SELECT pg_sleep(0.02)'); c.commit(); ok.append(1)
        T = [threading.Thread(target=ask, args=(c,)) for c in cs]; [t_.start() for t_ in T]; time.sleep(.25); adm = psycopg.connect(f'host=127.0.0.1 port={BOUNCE} dbname=pgbouncer user=postgres', autocommit=True, cursor_factory=psycopg.ClientCursor)
        k = adm.execute('SHOW POOLS'); n = [z.name for z in k.description]; o['SHOW POOLS'] = [{a: v for a, v in zip(n, row) if a in ('database', 'user', 'cl_active', 'cl_waiting', 'sv_active', 'sv_idle')} for row in k.fetchall() if row[0] == 'chat']; [t_.join() for t_ in T]; o['secs for 1,000 transactions of 20 ms'] = round(time.time() - t, 2); go[0] = False; W.join()
        o['answered'] = len(ok); o['most server connections'] = most[0]; o['processes for app now'] = p.one(app)
        try: psycopg.connect(d)
        except psycopg.Error as e: o['client 1,001'] = str(e).strip().split('FATAL:')[-1].strip()
        [c.close() for c in cs]; adm.close(); x.send_signal(signal.SIGINT); x.wait(20)
        # the setting that leaks: one server connection makes the order certain
        for name, a in (('SET', "SET statement_timeout = '3s'"), ('SET LOCAL', "SET LOCAL statement_timeout = '3s'")):
            x = up(1); A, C = psycopg.connect(d), psycopg.connect(d); v = [C.execute('SHOW statement_timeout').fetchone()[0]]; C.commit(); A.execute(a); v.append(A.execute('SHOW statement_timeout').fetchone()[0]); A.commit(); v.append(C.execute('SHOW statement_timeout').fetchone()[0]); C.commit(); r = {'B before, A, B after': v}
            C.execute('SET LOCAL application_name = \'b\''); r['B runs 4 s'] = tryit(C, 'SELECT pg_sleep(4)'); C.rollback(); A.close(); C.close(); x.send_signal(signal.SIGINT); x.wait(20); o[name] = r
        x = up(20); cs = [psycopg.connect(d) for _ in range(30)]; cs[0].execute("SET statement_timeout = '3s'"); cs[0].commit(); see = []
        for c in cs[1:]: see.append(c.execute('SHOW statement_timeout').fetchone()[0]); c.commit()
        o['one after the other, 29 other clients see'] = {k: see.count(k) for k in set(see)}; [c.close() for c in cs]
    finally: x.poll() is None and (x.send_signal(signal.SIGINT), x.wait(20))
    shutil.rmtree(B); stop_all()


def limits():
    o = OUT['limits'] = {}; p = fresh('prim', PORT); d = f'host=127.0.0.1 port={PORT} dbname=chat user=app'; con = lambda: psycopg.connect(d); early = con(); early.execute('SELECT 1'); early.commit(); p.run(rd('limits.sql')); c = con(); o['new connection'] = {k: c.execute('SHOW ' + k).fetchone()[0] for k in ('lock_timeout', 'statement_timeout', 'idle_in_transaction_session_timeout', 'transaction_timeout')}; o['a connection opened before'] = early.execute('SHOW statement_timeout').fetchone()[0]; o['postgres'] = p.one('SHOW statement_timeout'); c.close(); early.close()
    def case(f): c = con(); t = time.time(); r = f(c); r['secs'] = round(time.time() - t, 1); r['then SELECT 1'] = tryit(c, 'SELECT 1') if not c.closed else 'the connection is closed'; c.closed or c.rollback(); c.closed or r.update({'after ROLLBACK': tryit(c, 'SELECT 1')}); c.close(); o[f.__name__] = r
    def statement_timeout(c): return tryit(c, 'SELECT pg_sleep(8)')
    def lock_timeout(c):
        h = p.connect(); h.execute('BEGIN'); h.execute('UPDATE credits SET balance = 40 WHERE user_id = 2'); r = tryit(c, 'UPDATE credits SET balance = balance - 30 WHERE user_id = 2'); h.execute('ROLLBACK'); h.close(); return r
    def idle_in_transaction(c): c.execute('UPDATE credits SET balance = 40 WHERE user_id = 2'); pid = c.info.backend_pid; time.sleep(9); a = p.one(f"SELECT state FROM pg_stat_activity WHERE pid = {pid}"); time.sleep(3); g = p.one(f'SELECT count(*) FROM pg_stat_activity WHERE pid = {pid}'); r = tryit(c, 'SELECT 1'); r.update({'state after 9 s': a, 'sessions after 12 s': g, 'balance': p.one('SELECT balance FROM credits WHERE user_id = 2')}); return r
    def transaction_timeout(c):
        r = {}
        for k in range(12):
            r = tryit(c, 'SELECT pg_sleep(3)')
            if 'error' in r: r['answered before'] = k; break
        return r
    T = [threading.Thread(target=case, args=(f,)) for f in (statement_timeout, idle_in_transaction, transaction_timeout)]; [t.start() for t in T]; [t.join() for t in T]; case(lock_timeout); c = con(); c.execute("SET statement_timeout = 0"); o['the role can lift it itself'] = c.execute('SHOW statement_timeout').fetchone()[0]; c.close(); stop_all()


def agent():
    o = OUT['agent'] = {}; p = fresh('prim', PORT); p.run(rd('agent.sql')); c = psycopg.connect(f'host=127.0.0.1 port={PORT} dbname=chat user=agent', autocommit=True)
    for q in ('SELECT count(*) FROM messages', rd('wrong.sql').strip(), 'UPDATE credits SET balance = 0', 'DROP TABLE messages', 'SELECT pg_sleep(8)'): o[q] = tryit(c, q)
    o['SET works for it'] = tryit(c, "SET statement_timeout = '1h'"); c.close(); stop_all()


def problem():
    o = OUT['problem'] = {}; w = World('empty', PORT, F + '/small'); ALL.append(w); q = lambda: [b for b, in w.rows('SELECT balance FROM credits ORDER BY user_id')]; o['11:19:59'] = q(); w.run('CREATE TABLE credits_old AS SELECT * FROM credits'); w.run('UPDATE credits SET balance = 0'); o['11:20'] = q(); w.run('UPDATE credits SET balance = balance + 200 WHERE user_id = 2; UPDATE credits SET balance = balance + 60 WHERE user_id = 3'); o['later'] = q(); w.run(rd('add_old.sql')); o['repaired'] = q(); stop_all()


def extra():
    """Round 1: what a paused standby loses; what is left of deleted rows; SET in the program's own pool; the memory of a connection; server-wide limits and pg_dump; who may see the log folder; ending a session."""
    o = OUT['extra'] = {}; p = fresh('prim', PORT, extra="wal_keep_size = '1GB'"); app = f'host=127.0.0.1 port={PORT} dbname=chat user=app'
    o['old messages by time zone'] = {}
    for z in ('UTC', 'Etc/GMT+2', 'Europe/Berlin', 'America/Los_Angeles'): c = p.connect(options=f'-c timezone={z}'); o['old messages by time zone'][z] = c.execute(f'SELECT count(*) FROM messages WHERE {OLD}').fetchone()[0]; c.close()
    # a program's own pool: the setting stays on the connection
    c = psycopg.connect(app); c.execute("SET statement_timeout = '3s'"); c.commit(); o['own pool, next request sees'] = c.execute('SHOW statement_timeout').fetchone()[0]; c.commit()
    c.execute('SELECT count(*) FROM messages WHERE chat_id = 5000').fetchone(); c.commit(); sm = open(f'/proc/{c.info.backend_pid}/smaps_rollup').read(); o['private memory of one connection, kB'] = sum(int(x) for x in re.findall(r'Private_\w+:\s+(\d+)', sm))
    o['app and the log folder'] = tryit(c, 'SELECT sum(size) FROM pg_ls_waldir()'); c.rollback()
    # a session ended by hand
    c.execute('UPDATE credits SET balance = 40 WHERE user_id = 2'); p.rows(f'SELECT pg_terminate_backend({c.info.backend_pid})'); p.until(f'SELECT count(*) FROM pg_stat_activity WHERE pid = {c.info.backend_pid}', 0); o['ended by hand'] = {'then': tryit(c, 'SELECT 1'), 'balance': p.one('SELECT balance FROM credits WHERE user_id = 2')}
    # limits for the whole server: pg_dump switches them off for itself, CREATE INDEX does not
    p.run("ALTER SYSTEM SET statement_timeout = '2ms'"); p.rows('SELECT pg_reload_conf()'); time.sleep(.3); t = time.time(); x = subprocess.run([BIN + '/pg_dump', '-h', '127.0.0.1', '-p', str(PORT), '-U', 'postgres', '-f', F + '/dump.sql', 'chat'], capture_output=True, text=True)
    o['server-wide statement_timeout of 2 ms'] = {'pg_dump': x.returncode, 'secs': round(time.time() - t, 2), 'create index': tryit(p.connect(), 'CREATE INDEX ON messages (body, sent_at)')}; os.remove(F + '/dump.sql'); c = p.connect(); c.execute('SET statement_timeout = 0'); c.execute('ALTER SYSTEM RESET statement_timeout'); c.execute('SELECT pg_reload_conf()'); c.close(); time.sleep(.3); p.close()
    # the row versions that the DELETE leaves behind (autovacuum is off in the course's world)
    p.run('CREATE EXTENSION IF NOT EXISTS pageinspect'); c = p.connect(); c.execute('BEGIN'); n = c.execute(f'DELETE FROM messages WHERE {OLD}').rowcount; xid = c.execute('SELECT pg_current_xact_id()::text').fetchone()[0]; c.execute('COMMIT')
    left = lambda: p.one(f"SELECT count(*) FROM generate_series(0, pg_relation_size('messages') / 8192 - 1) b, heap_page_items(get_raw_page('messages', b::int)) i WHERE i.lp_flags = 1 AND i.t_xmax::text = '{xid}'")
    o['deleted versions'] = {'deleted': n, 'on the pages after COMMIT': left()}; p.one(N); o['deleted versions']['after one SELECT count(*)'] = left()
    # received but not repeated: nothing is lost
    r, _ = standby(p); caught_up(p, r); r.rows('SELECT pg_wal_replay_pause()'); r.until("SELECT pg_get_wal_replay_pause_state() = 'paused'"); a = p.one(N); write(p, 500, 'received, not repeated'); p.until('SELECT flush_lsn >= pg_current_wal_lsn() FROM pg_stat_replication')
    o['replay paused'] = {'before': a, 'behind': p.psql(rd('behind.sql')), 'standby shows': r.one(N)}; pm, kids = p.pid(), p.children(); os.kill(pm, signal.SIGKILL); p._conn = None
    while any(os.path.exists(f'/proc/{k}') for k in [pm] + kids): time.sleep(.01)
    r.psql('SELECT pg_promote();'); r.until('SELECT pg_is_in_recovery()', False); o['replay paused']['after the promotion'] = r.one(N); stop_all()


def short():
    """Round 2: the archived log ends before the recovery target."""
    o = OUT['short'] = {}; os.makedirs(F + '/backup/log', exist_ok=True); p = fresh('prim', PORT, extra="timezone = 'Etc/UTC'\nlog_timezone = 'Etc/UTC'\n" + rd('archive.conf')); sh(rd('backup.sh')); write(p, 20, 'x'); p.rows('SELECT pg_switch_wal()'); time.sleep(1)
    target = p.one("SELECT to_char(now() + interval '1 hour', 'YYYY-MM-DD HH24:MI:SS+00')"); os.makedirs(F + '/rest', exist_ok=True); sh(rd('restore_1.sh')); sh(rd('restore_2.sh').replace('@@TARGET@@', target))
    x = subprocess.run(['bash', '-c', real(rd('restore_3.sh'))], capture_output=True, text=True, env=ENV); o['start'] = x.returncode; log = open(F + '/rest/data.log').read(); o['fatal'] = [l.split('FATAL:')[1].strip() for l in log.split('\n') if 'FATAL:' in l]; o['server left running'] = os.path.exists(F + '/rest/data/postmaster.pid'); stop_all()


def watch():
    o = OUT['watch'] = {}; os.makedirs(F + '/backup/log'); p = fresh('prim', PORT, extra=rd('archive.conf')); r, _ = standby(p); write(p, 200, 'x'); p.rows('SELECT pg_switch_wal()'); p.until('SELECT archived_count > 0 FROM pg_stat_archiver'); caught_up(p, r); time.sleep(.3); idle = [psycopg.connect(f'host=127.0.0.1 port={PORT} dbname=chat user=app') for _ in range(10)]; o['watch.sql'] = p.psql(rd('watch.sql'), '-x'); [c.close() for c in idle]; stop_all()


if __name__ == '__main__':
    names = [a for a in sys.argv[1:] if not a.startswith('-')] or ['pitr', 'failover', 'slots', 'bouncer', 'limits', 'agent', 'problem', 'watch', 'extra', 'short']; f = H + '/l11.json'; old = json.load(open(f)) if os.path.exists(f) else {}; stop_all(); os.makedirs(F, exist_ok=True)
    try:
        for n in names: t = time.time(); globals()[n](); OUT[n]['run took, s'] = round(time.time() - t, 1); print(n, OUT[n]['run took, s'], flush=True)
    finally: stop_all()
    old.update(OUT); json.dump(old, open(os.environ.get('L11_OUT', f), 'w'), indent=1, default=str)
