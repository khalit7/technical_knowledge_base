"""Transcribe the post's figure data into inputs/figures.json (small, derived; the post's own files stay in scratch).

usage (from this src/ folder):
  python3 -I transcribe_figures.py <scratch>/figdata      # the JSON modules parsed (never run) out of the post's JS chunk

The post's interactive figures embed their data as JSON.parse('...') modules in one Next.js chunk (fetched 2026-11-30);
they were split out with re + json.loads into <scratch>/figdata/<module id>.json. This keeps only the numbers the page
shows or recomputes: no loss curves beyond the observed end points, no dataset samples (internal emails among them).
"""
import json, os, sys

D = sys.argv[1]
J = lambda k: json.load(open(os.path.join(D, k + '.json'), encoding='utf-8'))
out = {'_doc': 'written by transcribe_figures.py from the post\'s embedded figure data (fetched 2026-11-30); do not edit by hand. '
               'Bits throughout; the post\'s KB is 1000 bytes (8000 bits).'}

f3 = J('2255')  # Figure 3: v_proj LoRA, layer 23, measured against theory
out['fig3'] = {'m': 512, 'n': 1024, 'params_per_rank': f3['params_per_rank'],
               'theory': f3['theory'],
               'measured': [{'rank': x['rank'], 'bits': round(x['bits'], 1), 'params': x['params'], 'tokens': x['tokens'],
                             'dataset_bits': round(x['dataset_bits']), 'end_step': x['loss']['ends'][-1][0]} for x in f3['measured']]}

f4 = J('76147')  # Figure 4: bits per parameter against layers adapted, rank 4
rows = [dict(r, name=r['name']) for r in f4['rows']]
out['fig4'] = {'rank': f4['rank'], 'rows': [{'name': r['name'], 'layers': r['layers'], 'params': r['params'], 'modules': r['modules'],
                                              'bpp_inf': round(r['bits_per_param_infinite'], 4), 'bpp_16k': round(r['bits_per_param_16k'], 4),
                                              'theory_bpp': round(r['wilks'], 4), 'tokens': r['tokens'], 'base': r['loss']['base'],
                                              'ends': r['loss']['ends'], 'asymptote': r['loss']['fit']['asymptote']} for r in rows],
               'whole_model': {k: f4['whole_model'][k] for k in ('bits_per_param_infinite', 'bits_per_param_16k', 'wilks', 'params', 'wrapped')}}

f5 = J('78241')  # Figure 5: top-4-layer MLP LoRA, capacity by rank
out['fig5'] = {'description': f5['description'], 'capacity': f5['panel_b']['points'], 'fit_bpp': f5['panel_b']['fit_bits_per_param']}

f7 = J('10802')  # Figure 7: forgetting against learning, slope per family
out['fig7'] = {'families': f7['families']}

f8 = J('7709')  # Figure 8: predicted against measured rank on real datasets
out['fig8'] = {}
for part in ('top_mlp', 'whole_model'):
    p = f8[part]
    ds = []
    for x in p['datasets']:
        L = x['loss']
        T, loss = L['ends'][-1]
        ds.append({'label': x['label'], 'tokens': x['tokens'], 'bits': round(x['bits']), 'pred': round(x['predicted_rank'], 2),
                   'meas': round(x['measured_rank'], 2), 'upper_bound': x['upper_bound'], 'shares_inf': x['shares'],
                   'run_rank': L['rank'], 'run_last_step': T, 'run_share_last': round(1 - loss / L['base'], 4),
                   'run_share_inf': round(1 - L['fit']['asymptote'] / L['base'], 4), 'run_budgets': [e[0] for e in L['ends']]})
    out['fig8'][part] = {'datasets': ds, 'synth_points': p['synth_points'], 'share': p['share']}
json.dump(out, open('inputs/figures.json', 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
print('figures.json', os.path.getsize('inputs/figures.json'), 'bytes')
