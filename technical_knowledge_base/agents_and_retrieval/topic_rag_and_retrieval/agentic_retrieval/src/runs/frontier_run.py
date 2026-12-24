"""The frontier model as the one that decides (PLAN.md): frontier_run.py hotpot | code. Each step is a call that shows up to 10 separate questions with their own searches so far. CPU. Writes <BIG>/gen/opus.<task>.<arm>.json"""
import os, sys, re, json; TASK = sys.argv[1]; os.environ['L14_LIBRARY'] = 'hotpot' if TASK == 'hotpot' else 'code'; sys.argv = ['run.py', '7b', 'count' if TASK == 'hotpot' else 'code']
import run, copy; from library import *; from frontier import ask; from concurrent.futures import ThreadPoolExecutor
A = 'only a name, a date, a number, a short phrase, or yes or no' if TASK == 'hotpot' else 'the path of the file, as the tool prints it'
def lines(text, n):
    out = {}
    for l in text.split('\n'):
        m = re.match(r'\s*(\d+)[.\t :)]+\s*(SEARCH|ANSWER)\s*:\s*(.*)', l)
        if m and int(m[1]) <= n: out.setdefault(int(m[1]), (m[2], m[3].strip()))
    return out
def loop(qs, what, tool, find, limit=5, size=10):
    S = [{'q': q, 'steps': [], 'answer': None} for q in qs]
    def batch(B):
        for step in range(limit + 1):
            live = [s for s in B if s['answer'] is None]
            if not live: return
            parts = [f'### {i}\n{s["q"]["question"]}\n' + ''.join(f'\n[your search {j}] {x["query"]}\n{x["text"]}\n' for j, x in enumerate(s['steps'], 1)) for i, s in enumerate(live, 1)]
            say = f'For each question write one line: its number, a tab, and either "SEARCH: " and {tool[1]}, or "ANSWER: " and the answer ({A}).' if step < limit else f'No searches are left. For each question write one line: its number, a tab, "ANSWER: " and the answer ({A}).'
            r = lines(ask(f'Below are {len(live)} separate questions. {what} For each question you can {tool[0]}, one search at a time, at most {limit} times. Your searches so far and their results stand under the question. Search until you know the answer from the results.\n{say}\n\n' + '\n\n'.join(parts)), len(live))
            for i, s in enumerate(live, 1):
                k, v = r.get(i, (None, ''))
                if k == 'SEARCH' and step < limit:
                    try: ids, text = find(v)
                    except Exception as e: ids, text = [], f'Error: {e}'
                    s['steps'].append({'query': v, 'ids': ids, 'text': text})
                else: s['answer'] = v if k == 'ANSWER' else ''
    with ThreadPoolExecutor(4) as ex: list(ex.map(batch, [S[i:i + size] for i in range(0, len(S), size)]))
    return S
def save(arm, S, qs):
    R = []
    for q, s in zip(qs, S):
        r = {'id': q['id'], 'answer': s['answer'], 'found': [{'query': x['query'], 'ids': x['ids']} for x in s['steps']]}; ids = {i for x in s['steps'] for i in x['ids']}
        r |= (run.judge(s['answer'], q['answer']) | {'both': set(q['gold']) <= ids, 'one_of_two': bool(set(q['gold']) & ids)}) if TASK == 'hotpot' else {'right': (s['answer'] or '').strip(' `.').split(':')[0].split(', line')[0] == q['file'], 'texts': [x['text'] for x in s['steps']]}
        R.append(r)
    json.dump(R, open(f'{BIG}/gen/opus.{TASK}.{arm}.json', 'w'), ensure_ascii=False); n = len(R); print(arm, n, 'right', sum(r['right'] for r in R), 'both', sum(r.get('both', 0) for r in R), 'searches', sum(len(r['found']) for r in R) / n, 'no answer', sum(not r['answer'] for r in R), flush=True); return R
lib = run.lib
def once(qs, depth):
    def b(B):
        parts = [f'### {i}\n{q["question"]}\n' + (f'\n{lib.show(d)}\n' if (d := lib.find(q['question'], depth(q)) if depth(q) else []) else '') for i, q in enumerate(B, 1)]
        r = lines(ask(f'Below are {len(B)} separate questions' + (', each with paragraphs that a search in a library of Wikipedia paragraphs returned. Use these paragraphs.' if depth(B[0]) else '.') + f' For each question write one line: its number, a tab, "ANSWER: " and the answer ({A}).\n\n' + '\n\n'.join(parts)), len(B))
        return [{'answer': r.get(i, ('', ''))[1], 'steps': [{'query': q['question'], 'ids': lib.find(q['question'], depth(q)) if depth(q) else [], 'text': ''}]} for i, q in enumerate(B, 1)]
    with ThreadPoolExecutor(4) as ex: return [x for g in ex.map(b, [qs[i:i + 10] for i in range(0, len(qs), 10)]) for x in g]
if TASK == 'hotpot':
    qs = [q for q in json.load(open(BIG + '/hotpot_questions.json'))['count'] if q['type'] == 'bridge'][:40]
    def f(q): i = lib.find(q); return i, lib.show(i)
    L = save('loop', loop(qs, 'The answers stand in a library of Wikipedia paragraphs.', ('search that library (each search returns the 3 best matching paragraphs)', 'a query in a few words'), f), qs); n = {r['id']: 3 * max(1, len(r['found'])) for r in L}
    save('same', once(qs, lambda q: n[q['id']]), qs); save('one3', once(qs, lambda q: 3), qs); save('memory', once(qs, lambda q: 0), qs)
else:
    qs = [q for q in json.load(open(BIG + '/code_questions.json')) if q['kind'] == 'words']
    def s(q): i = lib.find(q, 5); return i, lib.show(i)
    def g(q): t = run.grep(q); return sorted({l.split(':', 1)[0] for l in t.split('\n') if l.startswith('vllm/')}), t
    W1 = 'Each asks for one Python file in the source code of vLLM.'
    save('grep', loop(qs, W1, ('grep the source code (a regular expression, case sensitive, line by line; each search returns the first 20 matching lines with their files, and the number of matching lines)', 'the regular expression'), g), qs)
    save('search', loop(qs, W1, ('search the source code by words and by meaning (each search returns the 5 best matching pieces of code with their files)', 'a query in a few words'), s), qs)
