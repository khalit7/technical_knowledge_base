"""Called by build.sh. Without arguments: writes parts/50_js_wl_data.js (what the figures draw) from l7.json. With files: prints them with @@FILE name@@ (a script of
this folder), @@OUT yourself@@ and @@OUT messages@@ (recorded output) and @@T@@ (the reading time in time.txt) filled in."""
import html, json, os, re, sys
H = os.path.dirname(os.path.abspath(__file__)); D = json.load(open(H + '/l7.json'))
if len(sys.argv) == 1:
    c = D['charge']; d = {'records': [[r['from'], r['to']] for r in c['records']], 'old': list(c['page position on disk before'].values()), 'dead': list(c['page position on disk after the kill'].values()), 'now': list(c['page position in memory after the commit'].values()),
         'pile': [[r['answered'], r['lost']] for r in D['pile']], 'replay': [round(r['log to replay after the kill'] / 1e6, 1) for r in D['checkpoints'] if r['full_page_writes'] == 'off']}
    open(H + '/../parts/50_js_wl_data.js', 'w').write('// written by lesson7/build_data.py from lesson7/l7.json (recorded on PostgreSQL 18.7); do not edit by hand\nwindow.WLD=' + json.dumps(d, separators=(',', ':')) + ';\n'); sys.exit()
e = lambda s: html.escape(s, quote=False)
def code(n): return re.sub(r'(?m)(--.*)$', r'<span class="c">\1</span>', e(open(f'{H}/{n}').read().rstrip('\n')))
def messages():
    out = []
    for l in D['puzzle']['server messages']:
        l = l.replace('LOG:  ', '')
        if 'interrupted' in l or 'checkpoint complete' in l: continue
        out.append(re.sub(r' system usage.*', '', l))
    return '\n'.join(out)
for f in sys.argv[1:]:
    s = open(f).read(); s = re.sub(r'@@FILE (\S+)@@', lambda m: code(m.group(1)), s)
    s = s.replace('@@OUT yourself@@', e(D['yourself'].strip('\n'))).replace('@@OUT messages@@', e(messages())).replace('@@T@@', open(H + '/time.txt').read().strip()); sys.stdout.write(s)
