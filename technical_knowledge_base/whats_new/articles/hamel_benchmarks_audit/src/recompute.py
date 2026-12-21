"""Recompute the numbers this page checks from public data, into inputs/derived.json (only derived numbers are kept).

usage (from this src/ folder; every input is fetched into a scratch folder, never into the repo):
  python3 -I recompute.py <scratch>/ds1000.json <scratch>/gdpx_aapl.html <scratch>/gdpx_ibex.html <scratch>/epoch_reviews.html <scratch>/etree_instruction.md

Inputs and how they were fetched (21 December 2026):
  ds1000.json         mteb/DS1000Retrieval, configs corpus and qrels (split test), through the Hugging Face datasets-server
                      rows API (https://datasets-server.huggingface.co/rows?dataset=mteb%2FDS1000Retrieval&config=<c>&split=test&offset=<k>&length=100),
                      saved as {"corpus": [...rows], "qrels": [...rows]}
  gdpx_*.html         https://gdpx.semianalysis.com/rollouts/aapl-qqq-leadlag and .../vt01-ibex-eco (the rollout JSON is embedded in the page)
  epoch_reviews.html  https://epoch.ai/benchmarks/reviews (the verdict counts in its filter bar)
  etree_instruction.md  https://raw.githubusercontent.com/datacurve-ai/deep-swe/0b9fabbb63b9104d678fe965e1632f2dd9eaa2ea/tasks/etree-xml-diff-patch/instruction.md
Nothing downloaded is executed; the files are parsed as data.
"""
import collections, hashlib, html, json, math, re, sys

ds, aapl, ibex, rev, etree = sys.argv[1:6]
out = {}

# 1. RTEB DS1000Retrieval: exact duplicate documents, and what ranking the uncredited copy first costs under nDCG@10
d = json.load(open(ds, encoding='utf-8'))
by = collections.defaultdict(list)
for r in d['corpus']:
    by[r['text']].append(r['id'])
groups = [v for v in by.values() if len(v) > 1]
txt = {r['id']: r['text'] for r in d['corpus']}
per_q = collections.Counter(q['query-id'] for q in d['qrels'])
q63 = [q['corpus-id'] for q in d['qrels'] if q['query-id'] == '00063']
out['rteb'] = {
    'docs': len(d['corpus']), 'queries': len(per_q), 'max_credited_per_query': max(per_q.values()),
    'docs_with_duplicate': sum(len(v) for v in groups), 'dup_groups': len(groups), 'distinct_texts': len(by),
    'group_sizes': dict(sorted(collections.Counter(len(v) for v in groups).items())),
    'q63_credited': q63, 'q63_copy_identical': txt.get('000000063') == txt.get('000000169'),
    'ndcg_rank2': round(1 / math.log2(3), 4),  # one relevant document found at rank 2: DCG 1/log2(3), ideal DCG 1
    'sha256_input': hashlib.sha256(open(ds, 'rb').read()).hexdigest(),
}

# 2. GDPx: the three Claude Opus 5.5 attempts on aapl-qqq-leadlag, and the Gemini 4 Argon run lengths on vt01-ibex-eco
def attempts(path, slug):
    s = html.unescape(open(path, encoding='utf-8').read()).replace('\\"', '"')
    got = {}
    for m in re.finditer(r'"id":"%s-(\d)","model":"[^"]+","lab":"[^"]+","harness":"([^"]+)","attempt":(\d),"score":([0-9.]+),"steps":(\d+),"calls":(\d+),"durationMs":(null|\d+)' % slug, s):
        got[int(m.group(3))] = {'harness': m.group(2), 'score': float(m.group(4)), 'ms': None if m.group(7) == 'null' else int(m.group(7))}
    return [got[k] for k in sorted(got)]
op = attempts(aapl, 'claude-opus-5-5')
ar = attempts(ibex, 'gemini-4-argon')
out['gdpx'] = {
    'opus_scores': [a['score'] for a in op], 'opus_mean': round(sum(a['score'] for a in op) / len(op), 4), 'opus_harness': op[0]['harness'] if op else None,
    'argon_minutes': [round(a['ms'] / 60000, 1) for a in ar if a['ms']], 'argon_scores': [a['score'] for a in ar], 'argon_harness': ar[0]['harness'] if ar else None,
}

# 3. Epoch AI's review list: verdict counts on the day it was read
s = re.sub(r'<script.*?</script>|<style.*?</style>', '', open(rev, encoding='utf-8').read(), flags=re.S)
L = [l.strip() for l in html.unescape(re.sub(r'<[^>]+>', '\n', s)).split('\n') if l.strip()]
i = L.index('Benchmarks reviewed')
cnt = {L[k]: int(L[k + 1]) for k in range(i, i + 7) if L[k] in ('Verified', 'Flawed', 'Not enough info')}
out['epoch'] = {'all': cnt, 'total': sum(cnt.values()), 'article_list': {'Flawed': 12, 'Verified': 7}}

# 4. DeepSWE's "short" prompt: characters and inline code spans
e = open(etree, encoding='utf-8').read().strip()
out['deepswe'] = {'chars': len(e), 'code_spans': e.count('`') // 2, 'words': len(e.split())}

json.dump(out, open('inputs/derived.json', 'w', encoding='utf-8'), indent=1)
print(json.dumps(out, indent=1))
