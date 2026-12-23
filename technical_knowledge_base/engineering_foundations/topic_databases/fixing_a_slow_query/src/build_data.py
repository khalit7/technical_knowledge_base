"""Writes parts/22_js_data.js (window.QPD, what the Advanced tab draws) from inputs/*.json, measured on PostgreSQL 16.2 for the pages that held these sections before.   python3 build_data.py"""
import json, os
H = os.path.dirname(os.path.abspath(__file__)); I = lambda f: json.load(open(os.path.join(H, 'inputs', f)))
en, ge, wl = I('engine.json'), I('generic.json'), I('workload.json'); d = {}
d['spill'] = {k: en['spill'][k]['rows'] for k in ['sort', 'hashjoin', 'hashagg']}
d['spill_sql'] = {k: en['spill'][k]['sql'] for k in ['sort', 'hashjoin', 'hashagg']}
d['spill_text'] = {k: [en['spill'][k]['text_small'], en['spill'][k]['text_big']] for k in ['sort', 'hashjoin', 'hashagg']}
d['parallel'] = en['parallel']['rows']; d['parallel_sql'] = en['parallel']['sql']; d['parallel_settings'] = json.loads(en['parallel']['settings'])
d['generic'] = {'rows_org1': ge['rows_org1'], 'seq': [77, 1234, 5555, 9001, 15000, 1, 1, 42]}
for k in ['auto', 'force_custom', 'hint']: d['generic'][k] = [{'ms': r['ms'], 'generic': r['generic'], 'cost': r['cost']} for r in ge[k]]
def topq(rows): return [{k: r[k] for k in ['query', 'calls', 'total_ms', 'mean_ms', 'max_ms', 'rows', 'hit', 'read', 'pct']} for r in rows]
d['workload'] = {'weights': wl['weights'], 'scripts': wl['scripts'], 'before': {'tps': wl['before']['tps'], 'lat': wl['before']['latency_avg_ms'], 'wall': wl['before']['wall_s'], 'top': topq(wl['before']['top'])},
  'after': {'tps': wl['after']['tps'], 'lat': wl['after']['latency_avg_ms'], 'wall': wl['after']['wall_s'], 'top': topq(wl['after']['top'])},
  'explain_before': wl['explain_before'], 'explain_after': wl['explain_after'], 'index_s': wl['index_build_s'], 'index_bytes': wl['index_bytes'],
  'log_duration': wl['log_sample']['duration'], 'log_plan': wl['log_sample']['auto_explain'], 'n_logged': wl['log_sample']['n_logged']}
d['app'] = I('app.json'); d['pagination'] = I('pagination.json'); d['n1'] = I('n1.json')
rep = I('n1_repeat.json'); d['n1']['repeat'] = [{'path': r['path'], 'n': r['n'], 'ms': {w: v['median_ms'] for w, v in r['ways'].items()}} for r in rep['runs']]
open(os.path.join(H, 'parts', '22_js_data.js'), 'w').write('window.QPD=' + json.dumps(d, separators=(',', ':')).replace('\u2014', '-') + ';\n')
