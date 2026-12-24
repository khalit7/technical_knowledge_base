"""The example of section 1 (after part C) and the changed fact of section 7 (after part E). `example.py list`: the claims that could serve; `example.py write <claim>`: out/example.json; `example.py changed_fact`: out/changed_fact.json. CPU."""
import common as C, json, sys
W, s = C.W, C.s; w = sys.argv[1]
if w in ('list', 'write'):
    a = C.answers('C'); U = json.load(open(f'{C.BIG}/passages_used.json')); ok = lambda q, h: W.verdict(a[f'{q}|80|{h}']['answer']) == s.label(q)
    if w == 'list':
        for q in C.A:
            if ok(q, 'search') and not ok(q, 'everything') and len(s.claims[q]) < 90: print(q, s.label(q), '|', s.claims[q], '|', a[f'{q}|80|search']['answer'][:200], '|| ALL:', a[f'{q}|80|everything']['answer'][:200])
    else:
        q = sys.argv[2]; C.write('example', {'claim': q, 'text': s.claims[q], 'label': s.label(q), 'of the 188: search right, everything wrong': sum(ok(x, 'search') and not ok(x, 'everything') for x in C.A), 'everything right, search wrong': sum(ok(x, 'everything') and not ok(x, 'search') for x in C.A),
            **{h: {'answer': a[f'{q}|80|{h}']['answer'], 'tokens': a[f'{q}|80|{h}']['tokens'], 'abstracts': [{'id': d, 'marked': d in s.rel[q], 'title': s.texts[d][:120]} for d in (U[f'{q}|80|{h}'] if h == 'search' else [])]} for h in ('search', 'everything')}, 'places of the marked in the 80': [U[f'{q}|80|everything'].index(d) + 1 for d in s.rel[q]]})
if w == 'changed_fact':
    # chosen after the first review from the 5 of the 48 (changed.py) that went wrong with dates: the only one where the newer round states the new value as a fact, on a later day, and wren gave the old value
    q = '7401057b'; a = C.answers('M'); n = C.answers('M_notes'); i = json.load(open(f'{C.BIG}/memory_info.json'))[q]; x = next(z for z in json.load(open(f'{C.BIG}/raw/longmemeval_s_cleaned.json')) if z['question_id'] == q)
    for h in ('nothing', 'short everything', 'short pieces', 'full newest', 'full pieces', 'full pieces, no dates', 'full pieces, rule'): print(h, '|', a[f'{q}|{h}']['answer'])
    for h in ('short summaries', 'full summaries'): print(h, '|', n[f'{q}|{h}']['answer'])
    said = [t['content'] for s in x['haystack_sessions'] for t in s if t['role'] == 'user']; rounds = len(said) + sum(bool(s) and s[0]['role'] != 'user' for s in x['haystack_sessions'])
    def quote(d, t, c, k=0): assert any(t in z for z in said), t; return {'d': d, 't': f'"... {t} ..."', 'c': c, 'n': k}
    ask = quote('29 May 2023', "Can you help me understand how many free night's stays I can redeem at any Hilton property", '--dim', 1); one = quote('29 May 2023', "I've accumulated enough points for a single free night's stay at any Hilton property", '--c2', 2); two = quote('30 May 2023', "I've accumulated enough points for two free night's stays at any Hilton property", '--c5', 4)
    assert i['order full'] == [[15, 2], [15, 4], [15, 6], [25, 0], [25, 6]] and i['evidence conversations'] == [15, 25]
    C.write('changed_fact', {'q': i['question'], 'asked': x['question_date'], 'first': min(x['haystack_dates']), 'talks': i['conversations'], 'rounds': rounds, 'tokens': i['tokens full'], 'show': [one, two], 'top': [ask, one, two], 'time': [one, two], 'a': a[f'{q}|full pieces']['answer'], 'right': i['answer']})
