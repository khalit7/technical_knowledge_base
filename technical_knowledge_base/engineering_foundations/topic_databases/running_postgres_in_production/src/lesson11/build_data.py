"""Called by build.sh. Without arguments: writes parts/50_js_rp_data.js (what the figures draw) from l11.json. With files: prints them with @@FILE name@@ (a script of
this folder), @@POOL@@ (pool.py), @@OUT name@@ (recorded output), @@V name@@ (recorded numbers) and @@T@@ (the reading time in time.txt) filled in."""
import html, json, os, re, sys
H = os.path.dirname(os.path.abspath(__file__)); D = json.load(open(H + '/l11.json')); P, F, S, B, L, W = (D[k] for k in ('pitr', 'failover', 'slots', 'bouncer', 'limits', 'watch'))
sec = lambda t: sum(int(x) * m for x, m in zip(t.split(':'), (3600, 60, 1))) - 14 * 3600      # seconds after 14:00
rows = lambda k: S['runs'][k]['seconds']
if len(sys.argv) == 1:
    def at(k, s): r = rows(k)[s - 1]; assert r['second'] == s; started = min(30, int((s - .1) * 3) + 1); held = r['open transactions, idle'] + r['working']; return {'t': s, 'held': held, 'wait': r['waiting'], 'done': r['answered'], 'ask': started - r['answered'] - held - r['waiting']}
    d = {'pitr': {'bk': sec(P['backup']['from']), 'n': [P['messages at the backup'], P['before']['primary'], P['after']['primary'], P['now'], P['at the end']]}, 'pool': [at('keeps_it', 2), at('keeps_it', 4), at('keeps_it', 10), at('gives_it_back', 10)], 'bn': {k: B['SHOW POOLS'][0][k] for k in ('cl_active', 'cl_waiting', 'sv_active')}}
    open(H + '/../parts/50_js_rp_data.js', 'w').write('// written by lesson11/build_data.py from lesson11/l11.json (recorded on PostgreSQL 18.7 and PgBouncer 1.26.2); do not edit by hand\nwindow.RPD=' + json.dumps(d, separators=(',', ':')) + ';\n'); sys.exit()
e = lambda s: html.escape(s, quote=False)
def code(n):
    t = open(f'{H}/{n}').read().rstrip('\n')
    if n == 'restore_2.sh': t = t.replace('@@TARGET@@', P['target'])
    return re.sub(r'(?m)((?:^|(?<=\s))(?:--|#) .*)$', r'<span class="c">\1</span>', e(t))
def pool(): t = open(H + '/pool.py').read().rstrip('\n'); return re.sub(r'(?m)(# .*)$', r'<span class="c">\1</span>', e(t))
def log(short):
    three = ('starting point-in-time', 'recovery stopping', 'pausing at'); keep = ('cannot stat', 'restored log file')
    out = [re.sub(r'^\S+ (\d\d:\d\d:\d\d)\.\d+ \S+ ', r'\1  ', re.sub(r'(\d\d:\d\d:\d\d)\.\d+(?=-\d\d)', r'\1', l)) for l in P['log'].split('\n') if any(k in l for k in (three if short else keep))]; assert len(out) == (3 if short else 5), out; return '\n'.join(out)
SET = dict(re.findall(r"(?m)^(\w+) = (.*)$", open(H + '/restore_2.sh').read().replace('@@TARGET@@', P['target'])))      # the settings of the restored server, one by one
bk = P['backup.sh'].split('\n'); med = F['busy']['median bytes']; per = F['bytes'] / 500; nr = F['busy']['not received, median']; ms = S['ms of connection per request, median']; g = S['runs']
OUT = {'backup': bk[-1], 'archiver': P['archiver'], 'log': log(1), 'fatal': D['short']['fatal'][0], 'waldump': re.sub(r'\s+len \(rec/tot\):.*?, (?=tx)|(?<=tx:)\s+|, prev \S+(?=,)', ' ', P['waldump'][0]), 'copy_back': P['copy_back.sh'].split('\n')[-1], 'refused_insert': F['standby says'].split('\n')[1], 'quiet': F['quiet'], 'promote': F['promote'], 'cut_off': F['behind before the kill'], 'refused': S['refused'], 'states': S['states.sql at second 7'], 'watch': W['watch.sql']}
V = {'after_s': P['after']['the standby had it after, s'], 'backup_s': P['backup']['secs'], 'backup_at': P['backup']['from'], 'off': re.search(r'[+-]\d\d(:\d\d)?$', P['target'])[0].replace('-', '−'), 'restore_s': P['restore secs'], 'busy_med': f'{med:,}', 'lag_ms': round(F['busy']['median replay_lag ms']), 'nr_med': f'{nr:,}', 'nr_max': f"{F['busy']['not received, max']:,}", 'busy_max': f"{F['busy']['max bytes']:,}", 'quiet_s': round(F['quiet for 5 s'][0], 1), 'promote_s': F['promote secs'],
     'cut_bytes': f"{F['bytes']:,}", 'per_msg': round(per), 'busy_msgs': f'about {round(nr / per)}', 'proc0': S['processes']['before'], 'proc40': S['processes']['with 40 connections'], 'slow_keep': round(g['keeps_it']['took']['max'], 1), 'slow_give': f"{g['gives_it_back']['took']['max']:.1f}", 'top_give': g['gives_it_back']['most connections in use'],
     'conn_ms': round(ms), 'conn_s': round(ms) / 1000, 'conn_n': round(3 * round(ms) / 1000, 3), 'bnc_idle': B['server connections, nobody asks'], 'bnc_ms': f"{round(1000 * B['secs for 1,000 transactions of 20 ms']):,}", 'log_mb': round(int(re.search(r'log_on_disk\s+\| (\d+)', W['watch.sql'])[1]) / 1e6), 'age': re.search(r'transaction_age\s+\| (\d+)', W['watch.sql'])[1]}
strip = lambda s: re.sub(r'(?m)[ \t]+$', '', s).strip('\n')
for f in sys.argv[1:]:
    s = open(f).read(); s = s.replace('@@POOL@@', pool()) if '@@POOL@@' in s else s
    s = re.sub(r'@@FILE (\S+)@@', lambda m: code(m[1]), s); s = re.sub(r'@@OUT (\S+)@@', lambda m: e(strip(OUT[m[1]])), s); s = re.sub(r'@@SET (\S+)@@', lambda m: e(m[1] + ' = ' + SET[m[1]]), s); s = re.sub(r'@@V (\S+)@@', lambda m: str(V[m[1]]), s)
    sys.stdout.write(s.replace('@@T@@', open(H + '/time.txt').read().strip()))
