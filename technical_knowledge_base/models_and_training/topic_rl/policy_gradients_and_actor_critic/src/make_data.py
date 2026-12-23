"""Write parts/40_js_l5_0data.js (window.PGL) from fog_pg.json: the numbers and curves lesson 5's figures draw."""
import json, os
H = os.path.dirname(os.path.abspath(__file__))
d = json.load(open(os.path.join(H, 'fog_pg.json')))
walk = json.load(open(os.path.join(H, 'ppo_walk.json')))   # one PPO iteration (ppo_walk.py)
r = lambda xs, k=3: [round(x, k) for x in xs]
c, p = d['curves'], d['ppo']
out = {
    'scan': [[a, round(b, 4)] for a, b, _ in d['scan']],
    'det': d['det'], 'uniformV': d['uniform']['V'], 'doors': d['doors'], 'episode': d['episode'],
    'curves': {'every': c['every'], 'episodes': c['episodes'],
               'rf_mean': r(c['reinforce']['J']['mean']), 'rf_p10': r(c['reinforce']['J']['p10']), 'rf_p90': r(c['reinforce']['J']['p90']),
               'base_mean': r(c['base']['J']['mean']), 'ac_mean': r(c['ac']['J']['mean']),
               'big_median': r(c['reinforce_big']['J']['median'])},
    'ppo': {k: r(p[k]['J']['median']) for k in ('one_epoch', 'ten_unclipped', 'ten_clipped')},
    'walk': walk,
}
with open(os.path.join(H, 'parts', '40_js_l5_0data.js'), 'w') as f:
    f.write('// written by src/make_data.py from src/fog_pg.json (src/fog_pg.py); do not edit by hand\nwindow.PGL=' + json.dumps(out, separators=(',', ':')) + ';\n')
print('wrote parts/40_js_l5_0data.js')
