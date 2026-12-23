"""Lesson 11: every number of the Reading tab, from the runs, into out/l11.json (and printed).
Inputs: $L11/runs/scifact_runs.json (retrieve.py), $L11/gen/7b.json (generate.py), $L11/gen/7b_depth.json
(generate_depth.py), judge_cache.jsonl (judge.py), out/nli.json (nli.py), the SciFact and RAGTruth releases in $L11/data.
Paired intervals: bootstrap over claims, 10,000 resamples, seed 0 (lesson 1). Usage: python3 analyse.py"""
import json, os, re, math, random
from collections import Counter
HERE = os.path.dirname(os.path.abspath(__file__))
L11 = os.path.expanduser(os.environ.get('L11', '~/kb_data/evaluation/l11'))
D = f'{L11}/data'
C = {d['_id']: d for d in map(json.loads, open(f'{D}/beir/scifact/corpus.jsonl'))}
claims = {str(x['id']): x for x in map(json.loads, open(f'{D}/rel/data/claims_dev.jsonl'))}
def label(q):
    ls = {e['label'] for d in claims[q]['evidence'].values() for e in d}
    return ls.pop() if ls else 'NEI'
qrels = {}
for i, l in enumerate(open(f'{D}/beir/scifact/qrels/test.tsv')):
    if i: a, b, s = l.rstrip('\n').split('\t'); qrels.setdefault(a, []).append(b)
RR = json.load(open(f'{L11}/runs/scifact_runs.json')); RUNS = RR['runs']; QIDS = RR['qids']
G = json.load(open(f'{L11}/gen/7b.json'))['answers']
GD = json.load(open(f'{L11}/gen/7b_depth.json'))['answers'] if os.path.exists(f'{L11}/gen/7b_depth.json') else {}
ANS = [q for q in QIDS if label(q) != 'NEI']; NEI = [q for q in QIDS if label(q) == 'NEI']
def verdict(a):
    a = a.strip().lower()
    for k, v in (('supported', 'SUPPORT'), ('contradicted', 'CONTRADICT'), ('unable', 'NEI')):
        if a.startswith(k): return v
    return 'OTHER'
def ranks(q, s): return [RUNS[s][q].index(d) + 1 if d in RUNS[s][q] else None for d in qrels[q]]
def inprompt(q, ctx, src=G): return bool(set(src[q][ctx]['ids']) & set(qrels[q]))
def right(q, ctx, src=G): return verdict(src[q][ctx]['answer']) == label(q)
def boot(diffs, n=10000, seed=0):
    rng = random.Random(seed); N = len(diffs); ms = []
    for _ in range(n): ms.append(sum(diffs[rng.randrange(N)] for _ in range(N)) / N)
    ms.sort(); return [round(ms[int(0.025 * n)], 4), round(ms[int(0.975 * n) - 1], 4)]
def one(q, s, k):   # per-claim metrics, trec_eval definitions (binary labels)
    rel = set(qrels[q]); ids = RUNS[s][q]; g = [1 if d in rel else 0 for d in ids]
    first = next((i + 1 for i, x in enumerate(g) if x), None)
    dcg = sum(x / math.log2(i + 2) for i, x in enumerate(g[:10])); idcg = sum(1 / math.log2(i + 2) for i in range(min(len(rel), 10)))
    return {'hit': float(any(g[:k])), 'recall': sum(g[:k]) / len(rel), 'precision': sum(g[:k]) / k,
            'rr10': 1 / first if first and first <= 10 else 0.0, 'ndcg10': dcg / idcg}
out = {}
# ---- the set
out['set'] = {'claims': len(QIDS), 'docs': len(C), 'by_label': dict(Counter(label(q) for q in QIDS)), 'answerable': len(ANS),
              'labelled_per_claim': dict(Counter(len(qrels[q]) for q in QIDS))}
# ---- retrieval, all 300 (BEIR standard) and the 188 answerable
out['retrieval'] = {}
for s in ('bm25', 'dense', 'hybrid'):
    for name, qs in (('all', QIDS), ('ans', ANS)):
        m = {}
        for k in (1, 3, 5, 10, 100):
            rows = [one(q, s, k) for q in qs]
            for f in ('hit', 'recall', 'precision'): m[f'{f}@{k}'] = round(sum(r[f] for r in rows) / len(qs), 4)
        rows = [one(q, s, 10) for q in qs]
        m['mrr@10'] = round(sum(r['rr10'] for r in rows) / len(qs), 4); m['ndcg@10'] = round(sum(r['ndcg10'] for r in rows) / len(qs), 4)
        out['retrieval'].setdefault(s, {})[name] = m
# ---- worked claims
def card(q, s, n=10):
    return {'ranks': ranks(q, s), 'top': [[d, C[d]['title'][:110], d in qrels[q]] for d in RUNS[s][q][:n]]}
out['worked'] = {}
for q in ('540', '1270', '54', '233'):
    out['worked'][q] = {'claim': claims[q]['claim'], 'label': label(q), 'labelled': [[d, C[d]['title']] for d in qrels[q]],
                        'bm25': card(q, 'bm25'), 'hybrid': card(q, 'hybrid'),
                        'metrics': {s: {k: one(q, s, k) for k in (3, 10)} for s in ('bm25', 'hybrid')},
                        'answers': {ctx: {'ids': G[q][ctx]['ids'], 'answer': G[q][ctx]['answer'], 'verdict': verdict(G[q][ctx]['answer'])} for ctx in ('bm25', 'hybrid', 'oracle')}}
# ---- the split on the 188 answerable claims, per context
def split(ctx, src=G, qs=ANS):
    c = Counter((inprompt(q, ctx, src), right(q, ctx, src)) for q in qs)
    return {'in_right': c[(True, True)], 'in_wrong': c[(True, False)], 'out_right': c[(False, True)], 'out_wrong': c[(False, False)]}
out['split'] = {ctx: split(ctx) for ctx in ('bm25', 'dense', 'hybrid', 'oracle')}
out['e2e'] = {ctx: {'ans': sum(right(q, ctx) for q in ANS), 'nei': sum(right(q, ctx) for q in NEI), 'all': sum(right(q, ctx) for q in QIDS),
                    'confusion': {f'{label(q)}>{v}': n for (q, v), n in []} } for ctx in ('bm25', 'dense', 'hybrid', 'oracle')}
for ctx in out['e2e']:
    out['e2e'][ctx]['confusion'] = dict(Counter(f'{label(q)}>{verdict(G[q][ctx]["answer"])}' for q in QIDS))
out['baselines'] = {'always_support_ans': sum(label(q) == 'SUPPORT' for q in ANS), 'always_support_all': sum(label(q) == 'SUPPORT' for q in QIDS),
                    'always_nei_all': len(NEI)}
# ---- depth and position
if GD:
    dep = {}
    for k in (1, 3, 5, 10):
        src = G if k == 3 else GD; ctx = 'bm25' if k == 3 else f'k{k}'
        dep[k] = {'hit_ans': sum(inprompt(q, ctx, src) for q in ANS), 'right_ans': sum(right(q, ctx, src) for q in ANS),
                  'right_nei': sum(right(q, ctx, src) for q in NEI), 'in_right': sum(inprompt(q, ctx, src) and right(q, ctx, src) for q in ANS)}
    out['depth'] = dep
    pos = {}
    for p in (1, 2, 3):
        pos[p] = {'right': sum(right(q, f'pos{p}', GD) for q in ANS), 'n': len(ANS),
                  'verdicts': dict(Counter(verdict(GD[q][f'pos{p}']['answer']) for q in ANS))}
    out['position'] = pos
    d12 = [right(q, 'pos1', GD) - right(q, 'pos2', GD) for q in ANS]; d13 = [right(q, 'pos1', GD) - right(q, 'pos3', GD) for q in ANS]
    out['position_paired'] = {'p1_minus_p2': [round(sum(d12) / len(d12), 4), boot(d12)], 'p1_minus_p3': [round(sum(d13) / len(d13), 4), boot(d13)]}
    d = [right(q, 'k10', GD) - right(q, 'bm25') for q in ANS]
    out['depth_paired'] = {'k10_minus_k3_ans': [round(sum(d) / len(d), 4), boot(d), sum(x > 0 for x in d), sum(x < 0 for x in d)]}
    for name, qs in (('nei', NEI), ('all', QIDS)):
        d = [right(q, 'k10', GD) - right(q, 'bm25') for q in qs]
        out['depth_paired'][f'k10_minus_k3_{name}'] = [round(sum(d) / len(d), 4), boot(d), sum(x > 0 for x in d), sum(x < 0 for x in d)]
    out['depth_nei_verdicts'] = {k: dict(Counter(verdict((G if k == 3 else GD)[q]['bm25' if k == 3 else f'k{k}']['answer']) for q in NEI)) for k in (1, 3, 5, 10)}
# ---- the comparison BM25 -> hybrid, paired over claims
cmpd = {}
nd = [one(q, 'hybrid', 10)['ndcg10'] - one(q, 'bm25', 10)['ndcg10'] for q in QIDS]
cmpd['ndcg10_all'] = [round(sum(nd) / len(nd), 4), boot(nd), sum(x > 1e-12 for x in nd), sum(x < -1e-12 for x in nd)]
h3 = [one(q, 'hybrid', 3)['hit'] - one(q, 'bm25', 3)['hit'] for q in ANS]
cmpd['hit3_ans'] = [round(sum(h3) / len(h3), 4), boot(h3), sum(x > 0 for x in h3), sum(x < 0 for x in h3)]
e = [right(q, 'hybrid') - right(q, 'bm25') for q in ANS]
cmpd['right_ans'] = [round(sum(e) / len(e), 4), boot(e), sum(x > 0 for x in e), sum(x < 0 for x in e)]
e = [right(q, 'hybrid') - right(q, 'bm25') for q in QIDS]
cmpd['right_all'] = [round(sum(e) / len(e), 4), boot(e), sum(x > 0 for x in e), sum(x < 0 for x in e)]
mean = lambda xs: sum(xs) / len(xs)
sd = lambda xs: (sum((x - mean(xs)) ** 2 for x in xs) / (len(xs) - 1)) ** .5
e = [right(q, 'hybrid') - right(q, 'bm25') for q in ANS]
cmpd['right_ans_se'] = round(sd(e) / len(e) ** .5, 4)
# the claims the swap fixed and broke, by where the evidence was
fx = Counter((inprompt(q, 'bm25'), inprompt(q, 'hybrid'), right(q, 'bm25'), right(q, 'hybrid')) for q in ANS if right(q, 'bm25') != right(q, 'hybrid'))
cmpd['changed'] = {f'{"in" if a else "out"}>{"in" if b else "out"} {"R" if c else "W"}>{"R" if d else "W"}': n for (a, b, c, d), n in fx.items()}
out['compare'] = cmpd
# ---- the judge on wren and on RAGTruth
J = {}
for l in open(f'{HERE}/judge_cache.jsonl'):
    r = json.loads(l); J[r['id']] = r
def faith(r):
    n = len(r['claims']); s = sum(c['verdict'] == 'supported' for c in r['claims'])
    return s, n
w = {}
WQ = [i.split('-')[1] for i in J if i.startswith('wren-') and J[i]['kind'] == 'wren']
rows = []
for q in WQ:
    s, n = faith(J['wren-' + q]); rows.append((q, s, n))
w['n'] = len(rows); w['claims'] = sum(n for _, _, n in rows); w['supported'] = sum(s for _, s, _ in rows)
w['all_supported'] = sum(s == n for _, s, n in rows); w['mean_faith'] = round(mean([s / n for _, s, n in rows if n]), 4)
w['claim_verdicts'] = dict(Counter(c['verdict'] for q in WQ for c in J['wren-' + q]['claims']))
w['by_label'] = {}
for L in ('SUPPORT', 'CONTRADICT', 'NEI'):
    qs = [q for q in WQ if label(q) == L]
    w['by_label'][L] = {'n': len(qs), 'faithful': sum(faith(J['wren-' + q])[0] == faith(J['wren-' + q])[1] for q in qs),
                        'right': sum(right(q, 'bm25') for q in qs)}
xt3 = Counter((faith(J['wren-' + q])[0] == faith(J['wren-' + q])[1], right(q, 'bm25'), label(q), verdict(G[q]['bm25']['answer'])) for q in WQ)
xt4 = Counter((inprompt(q, 'bm25'), verdict(G[q]['bm25']['answer'])) for q in WQ if label(q) != 'NEI' and not right(q, 'bm25') and faith(J['wren-' + q])[0] == faith(J['wren-' + q])[1])
w['faithful_wrong_answerable'] = {f'{"in" if a else "out"} {b}': n for (a, b), n in xt4.items()}
w['faith_right_label_verdict'] = {f'{"F" if a else "U"} {"R" if b else "W"} {c}>{d}': n for (a, b, c, d), n in sorted(xt3.items(), key=str)}
xt = Counter((faith(J['wren-' + q])[0] == faith(J['wren-' + q])[1], right(q, 'bm25')) for q in WQ)
w['faithful_x_right'] = {'faithful_right': xt[(True, True)], 'faithful_wrong': xt[(True, False)], 'unfaithful_right': xt[(False, True)], 'unfaithful_wrong': xt[(False, False)]}
qa = [q for q in WQ if label(q) != 'NEI']
xt2 = Counter((inprompt(q, 'bm25'), faith(J['wren-' + q])[0] == faith(J['wren-' + q])[1], right(q, 'bm25')) for q in qa)
w['ans_in_faith_right'] = {f'{"in" if a else "out"} {"F" if b else "U"} {"R" if c else "W"}': n for (a, b, c), n in xt2.items()}
# context precision from the judge's relevance flags against the labels (the 3 passages of each answer)
agree = Counter(); cp_j = []; cp_l = []
for q in WQ:
    rel = J['wren-' + q]['relevant']; ids = G[q]['bm25']['ids']
    if len(rel) != 3: continue
    lab_ = [d in qrels[q] for d in ids]
    for a, b in zip(rel, lab_): agree[(a, b)] += 1
    def ap(v):
        hits = 0; s = 0
        for i, x in enumerate(v):
            if x: hits += 1; s += hits / (i + 1)
        return s / hits if hits else 0.0
    cp_j.append(ap(rel)); cp_l.append(ap(lab_))
w['relevance_judge_vs_label'] = {f'judge {"rel" if a else "not"} / label {"rel" if b else "not"}': n for (a, b), n in agree.items()}
w['context_precision_mean'] = {'judge': round(mean(cp_j), 4), 'labels': round(mean(cp_l), 4)}
# citations: the passage numbers wren names, against the labels and the judge's supporting passages
WORDN = {'first': 1, 'second': 2, 'third': 3}
def cited(a):
    ns = set(int(x) for x in re.findall(r'[Pp]assage\s*(\d)', a))
    ns |= {WORDN[x.lower()] for x in re.findall(r'\b(first|second|third)\s+passage', a, flags=re.I)}
    return sorted(n for n in ns if 1 <= n <= 3)
cit = Counter(); cit_rows = []
for q in qa:
    ids = G[q]['bm25']['ids']; cs = cited(G[q]['bm25']['answer']); v = verdict(G[q]['bm25']['answer'])
    sup = {p for c in J['wren-' + q]['claims'] if c['verdict'] == 'supported' for p in c['passages']}
    for n in cs:
        cit['citations'] += 1; cit['cited_labelled'] += ids[n - 1] in qrels[q]; cit['cited_judge_support'] += n in sup
    if cs: cit['answers_citing'] += 1
    if inprompt(q, 'bm25') and v != 'NEI':
        cit['verdict_with_evidence_in_prompt'] += 1
        cit['cites_labelled'] += any(ids[n - 1] in qrels[q] for n in cs)
w['citations'] = dict(cit)
out['wren_judge'] = w
# worked judge outputs
out['judged'] = {k: J[k]['claims'] for k in ('wren-1270', 'wren-540', 'wren-54', 'wrenh-54', 'wrenh-540', 'wren-233') if k in J}
out['judged_relevant'] = {k: J[k]['relevant'] for k in out['judged']}
# ---- RAGTruth: judge and NLI against the annotators' spans
R = {r['id']: r for r in map(json.loads, open(f'{D}/ragtruth/response.jsonl'))}
SRC_QA = {x['source_id'] for x in map(json.loads, open(f'{D}/ragtruth/source_info.jsonl')) if x['task_type'] == 'QA'}
NLI = json.load(open(f'{HERE}/out/nli.json')) if os.path.exists(f'{HERE}/out/nli.json') else {}
def rates(pairs):   # pairs of (flagged, truth)
    tp = sum(f and t for f, t in pairs); fn = sum((not f) and t for f, t in pairs); tn = sum((not f) and (not t) for f, t in pairs); fp = sum(f and (not t) for f, t in pairs)
    sens = tp / (tp + fn) if tp + fn else None; spec = tn / (tn + fp) if tn + fp else None
    return {'tp': tp, 'fn': fn, 'tn': tn, 'fp': fp, 'sens': round(sens, 4), 'spec': round(spec, 4), 'J': round(sens + spec - 1, 4),
            'precision': round(tp / (tp + fp), 4) if tp + fp else None}
def jflag(r): return any(c['verdict'] != 'supported' for c in r['claims'])
rt = {}
for kind, pre in (('rt', 'rt-'), ('rt_long', 'rtlong-')):
    ids = [k for k in J if J[k]['kind'] == kind]
    pairs = [(jflag(J[k]), bool(R[k[len(pre):]]['labels'])) for k in ids]
    rt[kind] = {'judge': rates(pairs), 'n': len(ids)}
    if NLI: rt[kind]['nli'] = rates([(any(not s[2] for s in NLI[k]), bool(R[k[len(pre):]]['labels'])) for k in ids if k in NLI])
# the same 40 items at 3 and at 13 passages
same = [k[len('rtlong-'):] for k in J if J[k]['kind'] == 'rt_long']
ch = Counter((jflag(J['rt-' + i]), jflag(J['rtlong-' + i])) for i in same if 'rt-' + i in J)
rt['length_change'] = {f'3:{"flag" if a else "pass"} 13:{"flag" if b else "pass"}': n for (a, b), n in ch.items()}
rt['length_same'] = {'judge3': rates([(jflag(J['rt-' + i]), bool(R[i]['labels'])) for i in same]),
                     'judge13': rates([(jflag(J['rtlong-' + i]), bool(R[i]['labels'])) for i in same])}
# by-claim: which RAGTruth items the judge flagged and the annotators did not (first few, for reading)
fp = [k for k in J if J[k]['kind'] == 'rt' and jflag(J[k]) and not R[k[3:]]['labels']]
rt['judge_fp_ids'] = fp[:12]
rt['generators'] = dict(Counter(R[k[3:]]['model'] for k in J if J[k]['kind'] == 'rt'))
qa_good = [r for r in R.values() if r['split'] == 'test' and r['quality'] == 'good' and r['source_id'] in SRC_QA]
prev = sum(bool(r['labels']) for r in qa_good) / len(qa_good)
q1, q0 = rt['rt']['judge']['sens'], rt['rt']['judge']['spec']
rt['release'] = {'qa_test_good': len(qa_good), 'with_spans': sum(bool(r['labels']) for r in qa_good), 'prevalence': round(prev, 4),
                 'judge_precision_at_prevalence': round(q1 * prev / (q1 * prev + (1 - q0) * (1 - prev)), 4)}
p_w = 1 - w['all_supported'] / w['n']
rt['rogan_gladen_on_wren'] = {'flag_rate': round(p_w, 4), 'theta': round((p_w + q0 - 1) / (q0 + q1 - 1), 4)}
out['ragtruth'] = rt
out['calls'] = {'judge_calls': sum(1 for _ in open(f'{HERE}/calls.jsonl')), 'judged': len(J),
                'cost_usd': round(sum((json.loads(l).get('cost_usd') or 0) for l in open(f'{HERE}/judge_cache.jsonl')), 2),
                'mean_seconds': round(mean([json.loads(l)['seconds'] for l in open(f'{HERE}/judge_cache.jsonl')]), 1)}
json.dump(out, open(f'{HERE}/out/l11.json', 'w'), indent=1)
print(json.dumps({k: out[k] for k in out if k not in ('worked', 'judged', 'judged_relevant')}, indent=1))

# ---- round 1 of review (2026-12-23): the oracle paired, cited abstracts that hold no evidence, the 20 unfaithful-and-right, RAGAS-style context precision
r1 = {}
d = [right(q, 'oracle') - right(q, 'bm25') for q in ANS]
r1['oracle_paired'] = {'fixed': sum(x > 0 for x in d), 'broken': sum(x < 0 for x in d), 'diff': round(sum(d) / len(d), 4), 'ci': boot(d),
                       'bm25_wrong_still_wrong': sum(1 for q in ANS if not right(q, 'bm25') and not right(q, 'oracle')),
                       'prompts_with_one_passage': sum(1 for q in ANS if len(G[q]['oracle']['ids']) == 1),
                       'passages': dict(Counter(len(G[q]['oracle']['ids']) for q in ANS))}
# SciFact: qrels are the claim's cited abstracts; evidence = cited abstracts with a rationale (a labelled sentence set)
evid = {q: set(claims[q]['evidence'].keys()) for q in QIDS}
noev = [q for q in ANS if set(qrels[q]) - evid[q]]
r1['cited_without_evidence'] = {'answerable_claims': len(noev), 'ids': noev,
                                'all_cited_hold_none': [q for q in ANS if not (set(qrels[q]) & evid[q])]}
def inev(q, ctx, src=G): return bool(set(src[q][ctx]['ids']) & evid[q])
only_cited = [q for q in ANS if inprompt(q, 'bm25') and not inev(q, 'bm25')]
r1['in_prompt_only_through_nonevidence'] = only_cited
sp = Counter((inev(q, 'bm25'), right(q, 'bm25')) for q in ANS)
r1['split_by_evidence'] = {'in_right': sp[(True, True)], 'in_wrong': sp[(True, False)], 'out_right': sp[(False, True)], 'out_wrong': sp[(False, False)]}
if GD:
    r1['position_first_cited_no_evidence'] = [q for q in ANS if 'pos1' in GD[q] and qrels[q][0] not in evid[q]]
# the 20 unfaithful and right: is the verdict statement itself unsupported?
def verdict_stmt(r):
    for c in r['claims']:
        if re.match(r'(?i)the (given |provided )?passages? (do not |does not )?(support|contradict|are not enough|neither)|the request cannot|the claim (is|cannot)', c['claim']): return c
    return r['claims'][0] if r['claims'] else None
ur = [q for q in WQ if right(q, 'bm25') and faith(J['wren-' + q])[0] < faith(J['wren-' + q])[1] and label(q) != 'NEI']
r1['unfaithful_right_verdicts'] = {q: (verdict_stmt(J['wren-' + q]) or {}).get('verdict') for q in ur}
# context precision when no passage is judged relevant: 0 (RAGAS v0.4 divides by relevant count + 1e-10)
r1['wren_no_judged_relevant'] = sum(1 for q in WQ if not any(J['wren-' + q].get('relevant') or []))
r1['ragtruth_qa_test_all'] = sum(1 for r in R.values() if r['split'] == 'test' and r['source_id'] in SRC_QA)
r1['nat_freq'] = {'n': 1000, 'hall': round(1000 * prev), 'flag_hall': round(1000 * prev * q1), 'clean': 1000 - round(1000 * prev),
                  'flag_clean': round((1000 - round(1000 * prev)) * (1 - q0))}
d = [right(q, 'k1', GD) - right(q, 'bm25') for q in QIDS] if GD else []
if d: r1['k1_minus_k3_all'] = [round(sum(d) / len(d), 4), boot(d), sum(x > 0 for x in d), sum(x < 0 for x in d)]
def wilson(k, n, z=1.96):
    ph = k / n; c = (ph + z * z / (2 * n)) / (1 + z * z / n); h = z * math.sqrt(ph * (1 - ph) / n + z * z / (4 * n * n)) / (1 + z * z / n)
    return [round(c - h, 3), round(c + h, 3)]
r1['judge_spec_wilson'] = wilson(rt['rt']['judge']['tn'], rt['rt']['judge']['tn'] + rt['rt']['judge']['fp'])
# round 2: precision@3 ceiling from the number of marks; paired SEs of the two +4.3 gains
r1['wren_flag_wilson'] = wilson(50, 150)
r1['precision3_ceiling'] = round(sum(min(len(qrels[q]), 3) / 3 for q in QIDS) / len(QIDS), 4)
def pse(d): m = sum(d) / len(d); return round(math.sqrt(sum((x - m) ** 2 for x in d) / (len(d) - 1) / len(d)), 4)
r1['se_oracle_minus_bm25_ans'] = pse([right(q, 'oracle') - right(q, 'bm25') for q in ANS])
r1['se_hybrid_minus_bm25_ans'] = pse([right(q, 'hybrid') - right(q, 'bm25') for q in ANS])
out['round1'] = r1
json.dump(out, open(f'{HERE}/out/l11.json', 'w'), indent=1)
print(json.dumps(r1, indent=1))
# ---- review round 3: the 31 abstentions lost at k = 10 (right "Unable to answer" at k = 3, a verdict at k = 10, on
# claims without enough information), judged (kind depth10): is the k = 10 verdict supported by its ten passages, and by
# a marked abstract or an unmarked one?
r3 = {'depth10': Counter()}
for i in sorted(J):
    if J[i]['kind'] != 'depth10': continue
    q = i.split('-')[1]; ids = GD[q]['k10']['ids']
    v = [c for c in J[i]['claims'] if c['claim'].lower().startswith('the passages')]
    vv = v[0]['verdict'] if v else 'none'
    r3['depth10'][vv] += 1
    if vv == 'supported':
        r3['depth10']['supported_by_marked' if any(ids[p - 1] in qrels[q] for p in v[0]['passages']) else 'supported_by_unmarked_only'] += 1
out['round3'] = r3
json.dump(out, open(f'{HERE}/out/l11.json', 'w'), indent=1)
print(json.dumps(r3, indent=1))
