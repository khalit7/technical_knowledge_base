"""The world against itself. 1 the tiny world by hand in plain Python; 2 the browser's engine (node) against out/tiny.json, the prompts and 35,000 stems; 3 MiniLM's cosines again on the CPU;
4 every metric of the kept runs again with trec_eval's own code; 5 numbers.json and world_data.js are what their scripts write. CPU, about 1 minute. Usage: $P check_world.py"""
import json, math, os, re, subprocess, sys, numpy as np, ragw as W, build_numbers, tiny
bad = []; say = lambda ok, what: (print('ok  ' if ok else 'BAD ', what), ok or bad.append(what)); out = lambda n: json.load(open(f'{W.HERE}/out/{n}.json')); T, M, N = out('tiny'), out('tiny_models'), json.load(open(W.HERE + '/numbers.json')); r4 = lambda x: round(x, 4)
# 1. straight from the formula, no matrix
P = T['words']; n = len(P); avg = sum(map(len, P.values())) / n; ok = avg == T['average length'] and n == T['N'] == 8
for c, v in T['claims'].items():
    score = {}
    for p, ws in P.items():
        s = 0
        for w in v['words']:
            tf = ws.count(w); df = sum(w in x for x in P.values())
            if tf: s += math.log(1 + (n - df + 0.5) / (df + 0.5)) * tf * 1.9 / (tf + 0.9 * (0.6 + 0.4 * len(ws) / avg))
        if s: score[p] = s
    l = sorted(score, key=lambda p: -score[p]); ok &= [[p, r4(score[p])] for p in l] == v['ranking']['bm25']
    m = sorted(P, key=lambda p: -M['cosine']['minilm'][c][p]); f = {p: sum(1 / (61 + x.index(p)) for x in (l, m) if p in x) for p in P}; ok &= sorted(f.values(), reverse=True) == [x for _, x in v['ranking']['rrf']] or np.allclose(sorted(f.values(), reverse=True), [x for _, x in v['ranking']['rrf']], atol=1e-6)
    for k, x in v['ranking'].items(): at = [p for p, _ in x].index(tiny.C[c]['marked'][0]) + 1 if tiny.C[c]['marked'][0] in dict(x) else None; ok &= v['metrics'][k]['mrr@10'] == r4(1 / at if at else 0) and v['metrics'][k]['ndcg@10'] == r4(1 / math.log2(at + 1) if at else 0) and v['metrics'][k]['recall@3'] == float(bool(at and at <= 3))
say(ok, 'the tiny world, worked out from the formulas')
# 2. the browser's engine
vocab = sorted({w for t in W.scifact().texts.values() for w in re.findall('[a-z0-9]+', t.lower())}); js = '''const fs=require('fs');for(const f of ['world_data','world_engine','world_draw'])require(process.argv[2]+'/'+f+'.js');const E=RGE,D=RGW_DATA,bm=RGW.bm,o={claims:{},length:bm.len,avg:bm.avg,words:{}};for(const p in D.passages)o.words[p]=E.words(D.passages[p].text);
for(const c in D.claims){const t=D.claims[c].text,ws=E.words(t),r={};for(const k of ['bm25','minilm','rrf','ce-minilm','qwen3-rr'])r[k]=RGW.ranking(k,c);const parts={};for(const p in D.passages){const x={};for(const w of ws)if(bm.part(w,p))x[w]=bm.part(w,p);if(Object.keys(x).length)parts[p]=x}
const rel=Object.fromEntries(D.claims[c].marked.map(m=>[m,1])),pr={};for(const h of ['memory','words','meaning']){const u=D.wren[c][h].passages;pr[h]=E.prompt(t,u.length?u.map(n=>[D.passages[n].title.replace(/\\.+$/,''),D.passages[n].text]):null)}
o.claims[c]={words:ws,ranking:r,parts,df:Object.fromEntries(ws.map(w=>[w,bm.df(w)])),idf:Object.fromEntries(ws.map(w=>[w,bm.idf(w)])),metrics:Object.fromEntries(Object.entries(r).map(([k,l])=>[k,[1,3].map(n=>E.one(l.map(x=>x[0]),rel,n))])),prompts:pr,verdicts:Object.fromEntries(Object.entries(D.wren[c]).map(([h,a])=>[h,E.verdict(a.answer)]))}}
o.stems=JSON.parse(fs.readFileSync(0,'utf8')).map(E.stem);console.log(JSON.stringify(o))'''
B = json.loads(subprocess.run(['node', '-e', js, 'x', W.HERE], input=json.dumps(vocab), capture_output=True, text=True, check=True).stdout)
say(B['stems'] == [W.stem(w) for w in vocab], f'{len(vocab)} stems, browser and Python'); ok = B['words'] == P and B['length'] == T['length'] and B['avg'] == T['average length']
for c, v in T['claims'].items():
    b = B['claims'][c]; ok &= b['words'] == v['words'] and {p: {w: r4(x) for w, x in q.items()} for p, q in b['parts'].items()} == v['bm25 parts']
    for k in b['ranking']:
        d = 6 if k == 'rrf' else 4; same = [[p, round(x, d)] for p, x in b['ranking'][k]] == [[p, round(x, d)] for p, x in v['ranking'][k]]; ok &= same
        ok &= all(r4(b['metrics'][k][i][a]) == v['metrics'][k][f'{z}'] for i, q in ((0, 1), (1, 3)) for a, z in (('recall', f'recall@{q}'), ('hit', f'hit@{q}'), ('precision', f'precision@{q}'), ('rr', 'mrr@10'), ('ndcg', 'ndcg@10')))
    ok &= all(b['df'][w] == i['df'] and (not i['df'] or r4(b['idf'][w]) == i['idf']) for w, i in v['in the collection'].items())
    for h, pr in b['prompts'].items(): u = M['wren'][c][h]['passages']; ok &= pr == W.prompt(tiny.C[c]['text'], [(tiny.P[p]['title'].rstrip('.'), tiny.P[p]['text']) for p in u] or None) and b['verdicts'][h] == W.verdict(M['wren'][c][h]['answer'])
say(ok, "the browser's engine: words, BM25 word by word, five rankings, metrics, prompts, verdicts")
# 3. MiniLM again
m = W.encoder('minilm'); X = W.encode(m, tiny.TEXTS.values()); Q = W.encode(m, [c['text'] for c in tiny.C.values()]); say(all(abs(float(q @ x) - M['cosine']['minilm'][c][p]) < 1e-3 for c, q in zip(tiny.C, Q) for p, x in zip(tiny.P, X)), "MiniLM's cosines on the CPU, within 0.001")
# 4. trec_eval
import pytrec_eval
for set in ('scifact', 'nfcorpus'):
    s = getattr(W, set)(); have = {**out('retrieval')[set]['all'], **(out('rerank')['all'] if set == 'scifact' else {})}; ev = pytrec_eval.RelevanceEvaluator({q: s.rel[q] for q in s.test}, {'ndcg_cut.10', 'recall.10,100', 'success.1,3,10'}); worst = 0
    for k, v in have.items():
        r = W.run(set, k); e = ev.evaluate({q: {d: 1.0 / i for i, (d, _) in enumerate(r[q], 1)} for q in s.test if r[q]})
        for a, z in (('ndcg_cut_10', 'ndcg@10'), ('recall_10', 'recall@10'), ('recall_100', 'recall@100'), ('success_1', 'hit@1'), ('success_3', 'hit@3'), ('success_10', 'hit@10')): worst = max(worst, abs(sum(x[a] for x in e.values()) / len(s.test) - v[z]))
    say(worst < 6e-5, f'{set}: {len(have)} runs, 6 metrics each, trec_eval gives the same (largest difference {worst:.6f})')
# 5. files
say(open(W.HERE + '/numbers.json').read() == build_numbers.text(), 'numbers.json is what build_numbers.py writes'); say(N['tiny']['values'] == T, 'numbers.json holds the tiny world')
a = out('answers')['by how']; L = {'bm25': (125, 212), 'minilm': (123, 212), 'rrf-minilm': (133, 217), 'marked': (133, 226)}; say(all((a[k]['right of 188'], a[k]['right of 300 (lesson 11 counting)']) == v for k, v in L.items()), "wren's counts equal the published lesson 11: " + str(L))
print('FAIL ' + str(len(bad)) if bad else 'OK: every check passed'); sys.exit(len(bad))
