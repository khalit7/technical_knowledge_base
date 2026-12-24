"""Run by build.sh. Without arguments: writes parts/50_js_te_data.js (what the figures need of runs/*.json).
With "code": copies stdin to stdout and puts the page's code, taken from runs/loop.py, and the measured reading time into their slots."""
import html, json, os, re, sys
H = os.path.dirname(os.path.abspath(__file__)); L = lambda n: json.load(open(f'{H}/runs/{n}.json'))
if sys.argv[1:] == ['code']:
    src = open(f'{H}/runs/loop.py').read().split('# --- shown on the page\n')[1].split('# --- end of what is shown')[0].strip('\n')
    src = re.sub(r'(#.*)$', r'<span class="c">\1</span>', html.escape(src, quote=False), flags=re.M)
    t = json.load(open(f'{H}/reading_time.json')); r, c = L('results'), L('choose'); m, p = r['means'], r['paired']; f3 = lambda x: f'{x:.3f}'; mean = lambda v: f3(sum(v) / len(v))
    def rg(a, k): x = p[a][k]; s = lambda v: f'{v + 1e-9:+.3f}'.replace('-', '−').replace('+0.000', '0.000').replace('−0.000', '0.000'); return f"{s(x['diff'])} ({s(x['low']).replace('+', '')} to {s(x['high']).replace('+', '')})"
    row = lambda cells, on=0: f'<tr{" class=on" if on else ""}><td>{cells[0]}</td>' + ''.join(f'<td class="n">{x}</td>' for x in cells[1:]) + '</tr>'
    slot = {'GRID': '\n'.join(row([{'1e-05': '0.00001', '2e-05': '0.00002', '5e-05': '0.00005', '0.0001': '0.0001'}[l]] + [mean(v[n]) for n in ('25', '50', '100', '200', '400')], l == '2e-05') for l, v in c['grid'].items()),
            **{f'T{t_}': mean(v) for t_, v in c['temperature'].items()}, **{f'N{n}': f3(m[f'n{n}' if n < 400 else 'plain']['300']['ndcg@10']) for n in (25, 50, 100, 200, 400)},
            'NEGS': '\n'.join(row([lab, f3(m[a]['300']['ndcg@10']), rg(f'{a} minus plain', '300 ndcg@10') if a != 'plain' else '', f3(m[a]['nfcorpus']['ndcg@10']), rg(f'{a} minus plain', 'nfcorpus ndcg@10') if a != 'plain' else '']) for a, lab in (('plain', 'none, only the batch'), ('random', 'a random abstract'), ('bm25', 'one of the first ten of BM25'), ('self', 'one of the first ten of MiniLM'), ('margin', 'the same, after the margin rule below'), ('cleaned', 'the same, cleaned by the reranker'))),
            'MAT': '\n'.join(row([lab] + [f3(r['cut vectors'][a][f'300 at {d}']) for d in (384, 192, 96, 48)]) for a, lab in (('before', 'MiniLM as it was'), ('plain', 'trained on the 400, ordinary loss'), ('matryoshka', 'trained on the 400, Matryoshka loss')))}
    for k, a in (('F', 'food'), ('FG', 'food gentle'), ('FH', 'food half')):
        if a in m: slot.update({f'{k}_nf': f3(m[a]['nfcorpus']['ndcg@10']), f'{k}_sf': f3(m[a]['300']['ndcg@10']), f'{k}_nfg': rg(f'{a} minus before', 'nfcorpus ndcg@10'), f'{k}_sfg': rg(f'{a} minus before', '300 ndcg@10'), f'{k}_top': f"{m[a]['first three of the 188, claims']:.0f}"})
    slot.update({'BGE': '\n'.join(row([lab] + [x for g in ('300', 'nfcorpus') for x in (f3(m[a][g]['ndcg@10']), rg(f'{a} minus bge before', f'{g} ndcg@10') if a != 'bge before' else '')]) for a, lab in (('bge before', 'as it was'), ('bge plain', '400 clean claims'), ('bge cleaned', 'the same, with one cleaned hard wrong answer each'), ('bge leak', '400 claims with the leak'))),
                 'SY': f3(m['synthetic']['300']['ndcg@10']), 'SYG': rg('synthetic minus before', '300 ndcg@10'), 'SR': f3(m['synthetic+real']['300']['ndcg@10'])})
    raw = lambda x: (lambda s: f"{s(x['diff'])} ({s(x['low']).replace('+', '')} to {s(x['high']).replace('+', '')})")(lambda v: f'{v + 1e-9:+.3f}'.replace('-', '−').replace('+0.000', '0.000').replace('−0.000', '0.000')); nd = r['new documents']; sh = r.get('shuffled pairs')
    slot.update({'SHUF': f3(sh['mean']), 'SIZES': '\n'.join(row([lab, f3(m[a]['300']['ndcg@10']), rg(f'{a} minus plain', '300 ndcg@10') if a != 'plain' else ''], a == 'plain') for a, lab in (('plain', '32 pairs, 100 steps'), ('b8', '8 pairs, 100 steps'), ('accum', '32 in 4 parts of 8, accumulated, 100 steps'), ('b8 x4 updates', '8 pairs, 400 steps'), ('b128', '128 pairs, 100 steps'))),
                 'SHUFS': f"In section 5 we train the first network on 400 pairs. On the score used there it climbs from 0.017 to 0.259; subtracting the mean alone gives {f3(sh['mean vectors subtracted'][0])}." if sh else '', 'MEANS': f"Subtract the mean vector from each, and it finds a marked abstract in the first three for {sh['mean vectors subtracted'][1]} of the 188 claims instead of 2. MiniLM's 158 are still far away." if sh else '', 'FOODTOP': f"{m['food']['first three of the 188, claims']:.0f}"})
    for h in ('trained', 'new'):
        for a, k in (('after', 'A'), ('averaged', 'V')):
            for w, z in (('', ''), (', whole library', 'w')): o = nd[f'{a}, {h}{w}']; slot.update({f'{k}{z}_{h}_b': f3(o['before']), f'{k}{z}_{h}_s': f3(o['score']), f'{k}{z}_{h}_g': raw(o['gain'])}); slot[f'{k}{z}_d'] = raw(nd[f'{a}, gain on trained minus gain on new{w}'])
    page = sys.stdin.read()
    for k, v in slot.items(): page = page.replace(f'@@{k}@@', v)
    page = re.sub(r'@@M:([^|@]+)\|(\w+)@@', lambda x: f3(m[x[1]][x[2]]['ndcg@10']), page); page = re.sub(r'@@R:([^|@]+)\|(\w+)@@', lambda x: rg(x[1], x[2] + ' ndcg@10'), page); page = re.sub(r'@@H:([^|@]+)\|(\w+)@@', lambda x: rg(x[1], x[2] + ' hit@3'), page); page = re.sub(r'@@CUT:([^|@]+)@@', lambda x: raw(r['cut vectors, paired, the 300'][x[1]]), page)
    sys.stdout.write(page.replace('@@CODE@@', src).replace('@@READ@@', t['read']).replace('@@ADV@@', t['adv'])); sys.exit()
st, pr, ex, rs, ch = L('step'), L('pairs'), L('extras'), L('results'), L('choose'); m, p = rs['means'], rs['paired']; q = lambda a, k: [p[a][k][x] for x in ('diff', 'low', 'high')]
d = {'before': pr['before pairs']['claims']['obesity'], 'after': pr['after pairs']['claims']['obesity'], 'table': st['before']['table'], 'shares': st['before']['shares'], 'table2': st['after']['table'], 'shares2': st['after']['shares'],
     'lineup': {k: [v['the marked abstract is first'], v['mean loss']] for k, v in ex['line-up'].items()}, 'hard': {'row': ex['with one more column each']['table'][2], 'shares': ex['with one more column each']['shares'][2]},
     'leak': {k: {g: q(f'{a} minus before', f'{g} ndcg@10') for g in ('touched', 'free')} for k, a in (('all', 'leak all'), ('clean', 'plain'))},
     'newdocs': {k: {t: [rs['new documents'][f'{a}, {t}']['gain'][x] for x in ('diff', 'low', 'high')] for t in ('trained', 'new')} for k, a in (('full', 'after'), ('avg', 'averaged'))},
     'curve': {n: [m[a]['nfcorpus']['ndcg@10'], m[a]['300']['ndcg@10']] for n, a in ((0, 'before'), (100, 'food 100'), (400, 'food 400'), (1000, 'food 1000'), (2576, 'food')) if a in m}}
open(f'{H}/parts/50_js_te_data.js', 'w').write('// written by src/build_data.py from src/runs/*.json; do not edit by hand\nwindow.TED=' + json.dumps(d, separators=(',', ':'), ensure_ascii=False) + ';\n')
