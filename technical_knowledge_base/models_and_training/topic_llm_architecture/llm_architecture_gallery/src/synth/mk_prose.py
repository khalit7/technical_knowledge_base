"""Every computed number of the Reading tab, formatted once: ../out/prose.json, filled into @@key@@ by build.sh.
Sources: ../out/models6.json (read_models.py) and ../out/design128k.json (design128k.py)."""
import json, os
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
O = os.path.join(HERE, 'out')
M = json.load(open(os.path.join(O, 'models6.json')))
D = json.load(open(os.path.join(O, 'design128k.json')))
K = {'Llama 3.1 8B': 'll', 'Gemma 3 27B': 'gm', 'Qwen3 235B-A22B': 'qm', 'DeepSeek-V3': 'ds', 'gpt-oss-120b': 'go', 'Qwen3-Next 80B-A3B': 'qn'}
P = {}


def b(x):  # billions, 2 decimals
    return '%.2fB' % (x / 1e9)


def c(x):
    return f'{x:,}'


def kib(x):
    s = '%.1f' % x
    return s[:-2] if s.endswith('.0') else s


for r in M:
    k = K[r['name']]
    P[k + '_total'] = b(r['total'])
    P[k + '_active'] = b(r['active_noemb'])
    P[k + '_kv'] = kib(r['kv_per_token'] / 1024)
    P[k + '_held'] = '%.2f' % r['held_131072_GiB']
    P[k + '_share'] = '%.1f%%' % (100 * r['active_noemb'] / r['total'])
    P[k + '_ffnshare'] = '%.0f%%' % (100 * r['parts']['feed-forward (all experts)'] / r['total'])
    P[k + '_attshare'] = '%.1f%%' % (100 * r['parts']['attention'] / r['total'])
    P[k + '_emb'] = b(r['parts']['embedding'])
    P[k + '_meta'] = 'yes' if r.get('meta_agrees') else 'no'
    P[k + '_total_exact'] = c(r['total'])
    P[k + '_ratio'] = '%.1f' % (r['total'] / r['active_noemb'])
    P[k + '_activeemb'] = b(r['active'])
    if 'state_fp32_MiB' in r:
        P[k + '_state'] = '%.0f' % r['state_fp32_MiB']
go = [r for r in M if r['name'] == 'gpt-oss-120b'][0]
qn = next(r for r in M if r['name'].startswith('Qwen3-Next'))
P['qn_mixshare'] = '%.1f%%' % (100 * (qn['parts']['attention'] + qn['parts']['fixed-size layers']) / qn['total'])
P['go_emb_share'] = '%.1f%%' % (100 * 2 * go['parts']['embedding'] / go['total'])
P['go_active_withemb'] = b(go['active'])
P['go_attn_layer_KiB'] = '2'
for x in D['cands']:
    k = 'd_' + x['key']
    P[k + '_w'] = '%.1f' % x['weights_GiB']
    P[k + '_card'] = kib(x['card_KiB'])
    P[k + '_held'] = '%.2f' % x['held_GiB']
    P[k + '_left'] = '%.1f' % x['left_GiB']   # from the unrounded numbers (design128k.py)
    P[k + '_room'] = '%.1f' % x['room_GiB']
    P[k + '_n'] = str(x['requests'])
Q8 = D['llama8b_mxfp4']
P['d_q8_w'] = '%.2f' % Q8['weights_GiB']; P['d_q8_gqa'] = str(Q8['gqa_requests']); P['d_q8_win'] = str(Q8['win_requests'])
P['d_card'] = '%.1f' % D['card_GiB']
P['d_room'] = '%.1f' % D['room_GiB']
P['d_qn_bf16'] = '%.0f' % D['qnext_weights_bf16_GiB']
P['d_hyb_state'] = '%.0f' % (next(x for x in D['cands'] if x['key'] == 'hyb')['state_GiB'] * 1024)
json.dump(P, open(os.path.join(O, 'prose.json'), 'w'), indent=1, sort_keys=True)
print(len(P), 'numbers')
# the Reading tab's figures read the same numbers: parts/26_js_rc_data.js (window.RCD)
fig = dict(models=[dict(n=r['name'], total=r['total'], active=r['active_noemb'], held=r['held_131072_GiB'],
                        state=round(r.get('state_fp32_MiB', 0) / 1024, 4), parts=r['parts'], ffn_active=r['ffn_active'],
                        kinds=r['layer_kinds'], window=r['window']) for r in M],
           design=dict(card=D['card_GiB'], room=D['room_GiB'], cands=[dict(k=x['key'], n=x['name'], w=x['weights_GiB'], held=x['held_GiB'], req=x['requests']) for x in D['cands']]))
open(os.path.join(HERE, 'parts', '26_js_rc_data.js'), 'w').write('// written by src/synth/mk_prose.py from out/models6.json and out/design128k.json; do not edit\nwindow.RCD=' + json.dumps(fig, separators=(',', ':')) + ';\n')
