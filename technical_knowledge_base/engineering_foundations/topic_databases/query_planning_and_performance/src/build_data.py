"""Write parts/22_js_data.js (window.QPD) from the measured inputs/*.json. Run: python3 build_data.py"""
import json, os
H = os.path.dirname(os.path.abspath(__file__)); I = lambda f: json.load(open(os.path.join(H, 'inputs', f)))
cm, st, en, ge, wl, lp = I('cost_model.json'), I('stats.json'), I('engine.json'), I('generic.json'), I('workload.json'), I('lab_plans.json')
d = {}
d['cm'] = {'settings': {k: float(v) for k, v in cm['settings'].items()}, 'presets': {}}
for k, p in cm['presets'].items():
    q = {x: p[x] for x in ['table', 'index', 'col', 'a', 'relpages', 'reltuples', 'idxpages', 'idxtuples', 'fastlevel', 'null_frac', 'n_distinct', 'correlation', 'hist']}
    q['rows'] = [{'n': r['n'], 'chosen': r['chosen'], 'seq': r['seq']['total'], 'index': r['index']['total'], 'bitmap': r['bitmap']['total'], 'est': r['seq']['rows'],
                  'ms': {m: r['ms'][m]['ms'] for m in r['ms']} if 'ms' in r else None, 'pages': {m: r['ms'][m]['pages'] for m in r['ms']} if 'ms' in r else None} for r in p['rows']]
    d['cm']['presets'][k] = q
ps = st['pg_stats']
def arr(s): return [x.strip('"') for x in s.strip('{}').split(',')] if s else None
d['stats'] = {
  'country': {'mcv': arr(ps['users.country']['mcv']), 'mcf': [float(x) for x in arr(ps['users.country']['mcf'])], 'n_distinct': ps['users.country']['n_distinct'], 'corr': ps['users.country']['correlation'],
              'actual': json.loads(st['actual']['users.country'])},
  'plan': {'mcv': arr(ps['users.plan']['mcv']), 'mcf': [float(x) for x in arr(ps['users.plan']['mcf'])], 'actual': json.loads(st['actual']['users.plan'])},
  'tokens_hist': [int(x) for x in arr(ps['messages.tokens']['hist'])], 'tokens_mcv_n': len(arr(ps['messages.tokens']['mcv'])), 'tokens_nd': ps['messages.tokens']['n_distinct'],
  'corr': {k: ps[k]['correlation'] for k in ['messages.created_at', 'users.id', 'chats.user_id', 'messages.chat_id']},
  'nd': {'chats.user_id': [ps['chats.user_id']['n_distinct'], st['actual']['chats.user_id_distinct']], 'messages.chat_id': [ps['messages.chat_id']['n_distinct'], st['actual']['messages.chat_id_distinct']]},
  'target': st['target'], 'stale': {k: st['stale'][k] for k in ['before_load', 'after_load', 'after_analyze']},
  'stale_plans': [st['stale']['after_load_plan'], st['stale']['after_analyze_plan']],
  'ext': {k: v for k, v in st['ext'].items() if k != 'dep_values'}, 'ext_values': st['ext']['dep_values']}
d['timing'] = {k: en['timing'][k] for k in ['sql', 'plain_ms', 'analyze_timing_on_ms', 'analyze_timing_off_ms', 'sql2', 'plain2_ms', 'on2_ms']}
import re
d['timing']['clock_ns'] = float(re.search(r'Per loop time including overhead: ([0-9.]+) ns', en['timing']['pg_test_timing']).group(1))
d['geqo'] = en['geqo']['rows']; d['geqo_seeds'] = en['geqo']['seeds']
d['generic'] = {'rows_org1': ge['rows_org1']}  # the misestimate figure's last row; the rest of this run is on lesson 6's page
d['workload'] = {k: wl[k] for k in ['explain_before', 'explain_after']}  # the two plans of Fig. 1; the replayed workload is on lesson 6's page
d['lab'] = {k: v for k, v in lp.items()}
for k in ['joins', 'pooling']:
    d[k] = I(k + '.json')  # copied from the pages that recorded them by import_inputs.py
d['meta'] = {'version': cm['version'].split(' on ')[0], 'date': '2026-10-04'}
js = 'window.QPD=' + json.dumps(d, separators=(',', ':')) + ';\n'
js = js.replace('\u2014', '-')
open(os.path.join(H, 'parts', '22_js_data.js'), 'w').write(js)
print(len(js), 'bytes')
