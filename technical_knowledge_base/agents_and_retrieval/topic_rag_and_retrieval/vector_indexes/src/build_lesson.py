"""The lesson's numbers (Reading tab). Run by build.sh.
Without arguments: reads large/out/{flat_ivf,quality}.json and graphs.jsonl, writes parts/49_js_vx_data.js (the charts) and lesson_facts.json (every @@key@@ of the Reading tab).
With "code": copies stdin to stdout, filling @@CODE:block@@ from picture/ann.py, @@READ@@ and @@ADV@@ from reading_time.json and every @@key@@ of lesson_facts.json."""
import html, json, math, os, re, sys
H = os.path.dirname(os.path.abspath(__file__)); L = lambda p: json.load(open(f'{H}/{p}'))
if sys.argv[1:] == ['code']:
    src = open(f'{H}/picture/ann.py').read(); F = L('lesson_facts.json'); s = sys.stdin.read(); t = L('reading_time.json')
    def block(m):
        c = src.split(f'# BEGIN {m[1]}\n')[1].split(f'# END {m[1]}')[0].strip('\n'); c = 'import numpy as np\n\n' + c if m[1] in ('ivf', 'search') else c
        return re.sub(r'(#.*)$', r'<span class="c">\1</span>', html.escape(c, quote=False), flags=re.M)
    s = re.sub(r'@@CODE:(\w+)@@', block, s).replace('@@READ@@', t['read']).replace('@@ADV@@', t['adv'])
    sys.stdout.write(re.sub(r'@@(\w+)@@', lambda m: F.get(m[1], m[0]), s)); sys.exit()
A = L('large/out/flat_ivf.json'); G = [json.loads(l) for l in open(f'{H}/large/out/graphs.jsonl')]; Q = L('large/out/quality.json')
ivf = lambda n, nl: [r for r in A['ivf'] if r['n'] == n and r['nlist'] == nl]
def graph(n, g='layers', links='rule', M=16, efC=200, enter=None):
    enter = enter or ('first point' if g == 'flat' else 'top layer'); return [r for r in G if 'ef' in r and (r['n'], r['graph'], r['links'], r['M'], r['efC'], r['enter']) == (n, g, links, M, efC, enter)]
def built(n, g='layers', links='rule', M=16, efC=200): return [r for r in G if 'build_s' in r and (r['n'], r['graph'], r['links'], r['M'], r['efC']) == (n, g, links, M, efC)][0]
def at(rows, r, key):
    """cost at recall r, read between the two neighbouring settings (log of the cost against recall); None when no setting lies on each side"""
    rows = sorted(rows, key=lambda x: x['recall'])
    for a, b in zip(rows, rows[1:]):
        if a['recall'] < r <= b['recall'] and key in a and key in b: w = (r - a['recall']) / (b['recall'] - a['recall']); return math.exp(math.log(a[key]) * (1 - w) + math.log(b[key]) * w)
def sig(x, k=2):
    """k significant figures, with commas"""
    if x is None: return 'not reached'
    d = k - 1 - math.floor(math.log10(abs(x))); return f'{round(x, d):,.{max(0, d)}f}'
ms = lambda x: 'not reached' if x is None else f'{x:.2f}' if x < 10 else f'{x:.1f}' if x < 100 else f'{x:.0f}'
c = lambda x: f'{round(x):,}'; td = lambda *v: ''.join(f'<td class="n">{x}</td>' for x in v); BIG = 1_000_000
if __name__ == '__main__':
    W = A['wren']; EX = {r['n']: r for r in A['exact']}; F = dict(wren_ms=f"{W['ms']:.2f}", wren_mb=f"{W['MB']:.0f}", ex_qps=c(1000 / EX[BIG]['ms']), batch_ms=ms(A['batch']['ms_each']), faiss=A['faiss'])
    for n, r in EX.items(): F[f'ex_{n}'] = ms(r['ms'])
    I = ivf(BIG, 4096); g = graph(BIG); cr = A['cell_rank']; R = Q['runs']
    F.update(cr_span=f"{cr['cells_spanned_mean']:.1f}", cr_1=f"{100 * cr['share_rank1']:.0f}%", np1_cmp=c(I[0]['distances']), np1_missshare=f"{100 * (1 - I[0]['recall']):.0f}%")
    F['np_rows'] = '\n'.join(f'<tr><td>{r["nprobe"]}</td>' + td(f'{r["recall"]:.3f}', c(r['distances']), ms(r['ms']) + ' ms') + '</tr>' for r in I if r['nprobe'] in (1, 4, 16, 64, 256))
    F['nl_rows'] = '\n'.join(f'<tr><td>{c(nl)}</td>' + td(c(BIG / nl), sig(at(ivf(BIG, nl), .95, 'nprobe')), sig(at(ivf(BIG, nl), .95, 'distances'))) + '</tr>' for nl in (1024, 4096, 16384))
    F['ef_rows'] = '\n'.join(f'<tr><td>{r["ef"]}</td>' + td(f'{r["recall"]:.3f}', c(r['distances']), ms(r['ms']) + ' ms') + '</tr>' for r in g if r['ef'] in (10, 20, 40, 80, 160, 400))
    F.update(q32_rec=f"{R['32']['ann']:.2f}", q32_marked=f"{100 * R['32']['marked']:.1f}%", q32_first=f"{100 * R['32']['found_by_rank'][0]:.0f}", q32_tenth=f"{100 * R['32']['found_by_rank'][9]:.0f}", np256_ms=ms([r for r in I if r['nprobe'] == 256][0]['ms']))
    F['q_exact'] = f"{100 * R['exact']['marked']:.1f}%"; F['q_miss'] = f"{100 * (1 - R['exact']['marked']):.0f}%"
    E = {k: L(f'large/out/extra_{k}.json') for k in ('build', 'memory', 'search', 'quality')}; R.update({r['run'].split()[-1]: r for r in E['quality']['runs'] if r['run'] in ('ivf nprobe 256', 'ivf nprobe 1024')}); cmpr = {str(r['nprobe']): r['distances'] for r in I}; bt3 = {p: sorted(r['total_s'] for r in E['build']['runs'] if r['points_per_centre'] == p) for p in (64, 256)}      # seconds of three builds; other programs were running, so the quickest is shown and the slowest named
    assert abs([r for r in E['quality']['runs'] if r['run'] == 'ivf nprobe 32'][0]['marked'] - R['32']['marked']) < .003                # the index built again gives the same as the first one
    F.update({f'q{z}_loss': f"{R[z]['loss']:.1f}" for z in ('32', '256', '1024')}, q256_rec=f"{R['256']['ann']:.2f}", q1024_rec=f"{R['1024']['ann']:.2f}", q256_marked=f"{100 * R['256']['marked']:.1f}%", q1024_marked=f"{100 * R['1024']['marked']:.1f}%", ly_cmp=str(L('picture/picture.json')['layers']['measured']), np8_cmp=c(cmpr['8']))
    F['q_rows'] = '\n'.join(f'<tr><td>{c(cmpr[z])}</td>' + td(f"{R[z]['ann']:.3f}", f"{100 * R[z]['marked']:.1f}%") + '</tr>' for z in ('1024', '256', '32', '8'))
    pl = E['search']['place of the cell of a true neighbour among the centres']; F.update(pl_med=str(pl['median']), pl_95=str(pl['p95']))
    F['q_ci'] = 'Loss against exact search in points, with the 95% range over the questions (see {{A score is a sample|n:3ef5c17b0d0d8187a7b4e5b4ec4a546d}}): ' + ', '.join(f"{R[z]['loss']:.1f} ({R[z]['loss95'][0]:.1f} to {R[z]['loss95'][1]:.1f})" for z in ('1024', '256', '32', '8')) + '. '; F['h95_loss'] = f"{[r for r in E['quality']['runs'] if r['run'] == 'hnsw ef 160'][0]['loss']:.1f}"
    e40 = lambda rows: f"{[r for r in rows if r['ef'] == 40][0]['recall']:.3f}"; clo = graph(BIG, 'flat', 'closest'); fl = graph(BIG, 'flat')
    F['rule_rows'] = '\n'.join(f'<tr><td>{nm}</td>' + td(c(built(BIG, 'flat', k)['unreachable']), e40(rows), sig(at(rows, .95, 'distances'))) + '</tr>' for nm, k, rows in (('the rule', 'rule', fl), ('the nearest 16', 'closest', clo)))
    F['hnsw_rows'] = '\n'.join(f'<tr><td>{nm}</td>' + td(sig(at(rows, .95, 'distances')), ms(at(rows, .95, 'ms')) + ' ms') + '</tr>' for nm, rows in (('HNSW, with layers', g), ('the same, without layers', fl)))
    bi = [b for b in A['build'] if b['n'] == BIG and b['nlist'] == 4096][0]; bg = built(BIG); mi = lambda s: f'{s:.0f} seconds' if s < 60 else f'{s / 60:.0f} minutes'
    F.update(bd_graph=mi(bg['build_s']), bd_ivf=f"{bt3[64][0]:.0f} seconds", bd_big=mi(sum(b[k] for b in A['build'] if b['nlist'] == 16384 for k in ('train_s', 'add_s'))), mem_links=c(bg['bytes'] / BIG - 384 * 4 - 8))
    hmem = [r for r in map(json.loads, open(f'{H}/large/out/graph_extra.jsonl')) if r.get('index') == 'loaded from its file'][0]['memory_MB_beside_the_vectors']
    F['bd_note'] = f"each centre of IVF was trained on 64 vectors ({bt3[64][0]:.0f} s) or on 256, Faiss's default ({bt3[256][0]:.0f} s); the quickest of three builds each, the slowest took {bt3[64][-1]:.0f} and {bt3[256][-1]:.0f} s. The load was 3 to 5 when the quickest started, up to 15 for the others. HNSW: 158 s, at a load of about 4 to 5 just before, and 401 s in a second build at a load of about 20. All other numbers for IVF are from 64 vectors for each centre; the default needs {sig(at(E['search']['default'], .95, 'distances'))} comparisons for 0.95."
    b1 = [b for b in A['build'] if b['n'] == BIG and b['nlist'] == 1024][0]; q40 = graph(BIG, efC=40)[-1]; assert abs(q40['recall'] - .95) < .002
    F.update(b1k_s=f"{b1['train_s'] + b1['add_s']:.0f}", b1k_ms=sig(at(ivf(BIG, 1024), .95, 'ms')), bq_s=f"{built(BIG, efC=40)['build_s']:.0f}", bq_ms=sig(q40['ms'], 1))
    F['cmp_rows'] = '\n'.join(f'<tr><td>{nm}</td>' + td(*v) + '</tr>' for nm, v in (
        ('time for recall 0.95', (ms(EX[BIG]['ms']) + ' ms', ms(at(I, .95, 'ms')) + ' ms', ms(at(g, .95, 'ms')) + ' ms')), ('time for recall 0.99', ('the same', ms(at(I, .99, 'ms')) + ' ms', ms(at(g, .99, 'ms')) + ' ms')),
        ('comparisons for 0.95', (c(BIG), sig(at(I, .95, 'distances')), sig(at(g, .95, 'distances')))), ('building, 4 cores (IVF: 64 or 256 vectors for each centre)', ('none', f"{bt3[64][0]:.0f} or {bt3[256][0]:.0f} s", f"{bg['build_s']:.0f} s")), ('memory beside the 1,536 MB of vectors', ('none', c(E['memory']['ivf_MB_beside_the_vectors']) + ' MB', c(hmem) + ' MB'))))
    N = (3906, 15625, 62500, 250000, BIG); best = {n: min(((v, nl) for nl in sorted({r['nlist'] for r in A['ivf'] if r['n'] == n}) if (v := at(ivf(n, nl), .95, 'distances'))), default=None) for n in N}; hn = {n: at(graph(n), .95, 'distances') for n in N}
    F['gr_ivf'] = f'{best[BIG][0] / best[62500][0]:.1f}'; F['gr_hnsw'] = f'{hn[BIG] / hn[62500]:.1f}' if hn[62500] else '@@MISSING@@'
    bt = {n: at(ivf(n, best[n][1]), .95, 'ms') for n in (62500, BIG)}; F.update(gt_ex=f"{EX[BIG]['ms'] / EX[62500]['ms']:.0f}", gt_ivf=f'{bt[BIG] / bt[62500]:.1f}', gt_hnsw=f"{at(g, .95, 'ms') / at(graph(62500), .95, 'ms'):.1f}", big95=ms(at(ivf(BIG, 16384), .95, 'ms')))
    x = lambda p, q, k=2: sig(p / q, k); m95 = at(g, .95, 'ms'); i95 = at(I, .95, 'ms')
    F.update(rule_more=f"{100 * (at(clo, .95, 'distances') / at(fl, .95, 'distances') - 1):.0f}%", hub_most=c(built(BIG)['most_incoming']), hn_vs_ex=x(EX[BIG]['ms'], m95), hn_vs_ivf=x(i95, m95, 1), hn_vs_ivf_c=x(at(I, .95, 'distances'), at(g, .95, 'distances')),
             ef40_small=f'{100 * float(e40(graph(62500))):.0f}%', ef40_big=f'{100 * float(e40(g)):.0f}%', hn_qps=sig(1000 / m95))
    if at(g, .99, 'ms'): F.update(hn_99=x(at(g, .99, 'ms'), m95), ivf_99=x(at(I, .99, 'ms'), i95))
    def bd(M, e):
        s, r = built(BIG, M=M, efC=e), graph(BIG, M=M, efC=e); d = at(r, .95, 'distances'); return f'<tr><td>{M}</td>' + td(e, mi(s['build_s']), f"{(s['bytes'] - BIG * 1544) / 1e6:.0f} MB", sig(d) if d else 'over ' + sig(max(x['distances'] for x in r))) + '</tr>'
    F['bd_rows'] = '\n'.join(bd(*k) for k in ((8, 200), (16, 200), (32, 200), (16, 40)))
    rq = L('large/out/question.json') if os.path.exists(f'{H}/large/out/question.json') else None
    if rq:
        e = lambda s: html.escape(s, quote=False); li = lambda r, side: '<li class="' + ' '.join(k for k, on in (('miss', side == 'l' and r['in'] == 'exact'), ('new', side == 'r' and r['in'] == 'index'), ('mk', r['marked'])) if on) + '">' + e(r['title']) + (' ✓' if r['marked'] else '') + '</li>'
        F.update(rq_text=e(rq['text']), rq_hit=str(rq['hit']), rq_rec=f"{rq['hit'] / 10:.1f}", rq_left='<ol>' + ''.join(li(r, 'l') for r in rq['exact']) + '</ol>', rq_right='<ol>' + ''.join(li(r, 'r') for r in rq['index']) + '</ol>')
    json.dump(F, open(f'{H}/lesson_facts.json', 'w'), indent=1, ensure_ascii=False)
    P = lambda rows, k, tip: [[round(r[k], 4), r['recall'], f'{tip} {r[tip]}: {r["recall"]}'] for r in rows if k in r]
    T = [.01, .1, 1, 10, 100]; Y = [0, 1, [0, .2, .4, .6, .8, 1]]; charts = [
        ['vx-exf', dict(x=[3000, 1.5e6, [1e4, 1e5, 1e6]], y=[.01, 200, T], xlog=1, ylog=1, xf='n', yf='ms', xl='stored vectors', yl='milliseconds for one question', series=[dict(c='exact', pts=[[n, r['ms'], f'{n}: {r["ms"]} ms'] for n, r in EX.items()]), dict(c='var(--c4)', pts=[[W['n'], W['ms'], 'wren']], labs=[[0, "wren's library", 'start', 9, 14]])], label='Time of exact search against the number of vectors')],
        ['vx-npf', dict(x=[.02, 100, T], y=Y, xlog=1, xf='ms', xl='milliseconds for one question', yl='ANN recall@10', series=[dict(c='ivf', pts=P(I, 'ms', 'nprobe'), labs=[[i, str(r['nprobe']), 'start', 8, 14] for i, r in enumerate(I) if i % 2 == 0 and r['nprobe'] < 1000]), dict(c='exact', pts=[[EX[BIG]['ms'], 1, 'exact']], labs=[[0, 'exact', 'middle', 0, 18]])], label='Recall against time for IVF')],
        ['vx-hnf', dict(x=[.02, 10, T[:4]], y=[.6, 1, [.6, .7, .8, .9, 1]], xlog=1, xf='ms', xl='milliseconds for one question', yl='ANN recall@10', series=[dict(c='graph', pts=P(g, 'ms', 'ef'), labs=[[6, 'with layers', 'end', -10, -4]]), dict(c='flat', dash=1, pts=P(fl, 'ms', 'ef'), labs=[[3, 'without (dashed)', 'start', 10, 14]])], label='HNSW with and without its layers')],
        ['vx-frf', dict(x=[.02, 100, T], y=[.2, 1, [.2, .4, .6, .8, 1]], xlog=1, xf='ms', xl='milliseconds for one question', yl='ANN recall@10', series=[dict(c='graph', pts=P(g, 'ms', 'ef'), labs=[[5, 'HNSW', 'end', -10, -6]]), dict(c='ivf', pts=P(I, 'ms', 'nprobe'), labs=[[5, 'IVF', 'start', 12, 8]]), dict(c='exact', pts=[[EX[BIG]['ms'], 1, 'exact']], labs=[[0, 'exact', 'middle', 0, 18]])], label='Recall against time for all three')],
        ['vx-grf', dict(x=[3000, 1.5e6, [1e4, 1e5, 1e6]], y=[100, 1.2e6, [100, 1000, 1e4, 1e5, 1e6]], xlog=1, ylog=1, xf='n', yf='n', xl='stored vectors', yl='comparisons for recall 0.95', series=[dict(c='exact', pts=[[n, n, 'exact'] for n in N], labs=[[3, 'exact', 'end', -8, -8]]), dict(c='ivf', pts=[[n, round(b[0]), f'IVF, {b[1]} cells'] for n, b in best.items() if b], labs=[[3, 'IVF', 'end', -8, -8]]), dict(c='graph', pts=[[n, round(v), 'HNSW'] for n, v in hn.items() if v], labs=[[3, 'HNSW', 'end', -4, -10]])], label='Comparisons against library size')]]
    open(f'{H}/parts/49_js_vx_data.js', 'w').write('// written by src/build_lesson.py from src/large/out; do not edit by hand\nwindow.VXD=' + json.dumps({'charts': charts}, separators=(',', ':')) + ';\n')
    print('best cells per size', best, '\nHNSW per size', hn)
