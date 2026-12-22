"""Recompute every number the page's JavaScript derives, independently in Python, and check the HTML against the measured data.
Run: python3 recompute.py   (stdlib only) -> recompute_out.json ; then node check_recompute.mjs compares the page's JS with it.
1. Consistency lab: linearizable / sequentially consistent verdicts of each history by brute force.
2. Measured replication table in parts/30_tab_adv_a.html against inputs/replication_local.json.
3. Small derived numbers quoted in the text."""
import json, re, itertools, os
H = os.path.dirname(os.path.abspath(__file__))
out = {}

# ---- 1. histories ----
from histories_def import HIST
def legal(seq):
    val = 0
    for op in seq:
        if op['f'] == 'w': val = op['v']
        elif op['v'] != val: return False
    return True
def check(h, real_time):
    ops = [dict(o, id=i) for i, o in enumerate(h['ops'])]
    for perm in itertools.permutations(ops):
        pos = {o['id']: k for k, o in enumerate(perm)}
        ok = True
        for a in ops:
            for b in ops:
                if a is b: continue
                if a['p'] == b['p'] and a['s'] < b['s'] and pos[a['id']] > pos[b['id']]: ok = False; break
                if real_time and a['e'] < b['s'] and pos[a['id']] > pos[b['id']]: ok = False; break
            if not ok: break
        if ok and legal(perm): return True
    return False
out['defs'] = {'HIST': HIST}
out['hist'] = {h['id']: {'lin': check(h, True), 'seq': check(h, False)} for h in HIST}

# ---- 2. measured table ----
m = json.load(open(os.path.join(H, 'inputs/replication_local.json')))['modes']
html = open(os.path.join(H, 'parts/30_tab_adv_a.html')).read()
rows = {'async': 'Asynchronous (default)', 'sync_on': 'Synchronous, <code>on</code>', 'remote_apply': 'Synchronous, <code>remote_apply</code>', 'async_lsn_wait': 'Asynchronous + client waits'}
bad = []
for k, label in rows.items():
    i = html.index(label); row = html[i:html.index('</tr>', i)]
    for f in ('write_ms_median', 'write_ms_p99'):
        if ('%.3f ms' % m[k][f]) not in row: bad.append((k, f, m[k][f]))
    if ('{:,}'.format(m[k]['stale_reads'])) not in row: bad.append((k, 'stale', m[k]['stale_reads']))
for v in ['%.3f ms' % m['async']['visible_after_ms_median'], '%.3f ms' % m['async_lsn_wait']['lsn_wait_ms_median'], '%.3f ms' % m['async_lsn_wait']['lsn_wait_ms_p99'], '%.2f%%' % m['async']['stale_pct']]:
    if v not in html: bad.append(('text', v))
out['measured_table_mismatches'] = bad

# ---- 3. derived numbers in the text ----
out['derived'] = {
    'majority_4': 4 // 2 + 1, 'tolerates_4': 4 - (4 // 2 + 1), 'tolerates_3': 3 - (3 // 2 + 1),   # three or five members, not four
    'quorum_dynamo_overlap': 2 + 2 - 3,
}
json.dump(out, open(os.path.join(H, 'recompute_out.json'), 'w'), indent=0)
print('measured table mismatches:', bad)
print('hist verdicts:', out['hist'])
print('derived:', out['derived'])
