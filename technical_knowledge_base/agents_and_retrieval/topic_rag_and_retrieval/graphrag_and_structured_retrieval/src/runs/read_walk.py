"""Lesson 14's reader on the graph's paragraphs: its run.py unchanged, with the search replaced by the walk (server on port 8017).
read_walk.py <practice|count> <variant> <arm> ...   arms: g3 g6 g15 (as many paragraphs), gsame (as many as the loop told to plan read for the same question), gloop (that loop, its search tool walks the graph)"""
import json, os, sys, threading
PART, V, *ARMS = sys.argv[1:]; HERE = os.path.dirname(os.path.abspath(__file__)); import graph as G; from graph import BIG
R14 = G.T + '/agentic_retrieval/src/runs'; sys.path.insert(0, R14); sys.argv = ['run.py', '7b', 'practice' if PART == 'practice' else 'count']; import run; from openai import OpenAI
run.real = OpenAI(base_url='http://localhost:8017/v1', api_key='none'); from walk import Walk, SEEDS, names as split, inside, questions, merged, L14
Q = questions(PART); Q = [q for q in Q if q['type'] == 'bridge']; first = json.load(open(f'{BIG}/gen/walk.{PART}.{V}.json')); byq = {q['question']: q['id'] for q in Q}; plain = run.lib.find; w = Walk(); w.link(['x']); lk = threading.Lock(); c = G.client()
def names(q): return inside(split(G.call(c, SEEDS.format(q=q), 80)['text']), q)
def find(q, k=3):
    if q in byq: return first[byq[q]]['ids'][:k]                                    # the question itself: the walk that is saved
    n = names(q)
    with lk: return w.rank(n, plain(q, 20) if V == 'b' else (), k)[0]
run.lib.find = find; loopc = {r['id']: r for r in json.load(open(f'{L14}/gen/7b.{PART}.loop-C.json'))}
for a in ARMS:
    run.chosen = {'7b': {'loop': 'C', 'one': 'Q'}}; arm = {'g3': 'one3', 'g6': 'one6', 'g15': 'one15', 'gsame': 'same', 'gloop': 'loop'}[a]; r = run.do(arm, Q, loopc, 24); json.dump(r, open(f'{BIG}/gen/read.{PART}.{V}.{a}.json', 'w'), ensure_ascii=False)
    print(PART, V, a, len(r), 'right', sum(run.judge(run.loose(x['messages']), next(q['answer'] for q in Q if q['id'] == x['id']))['right'] for x in r), 'strict', sum(x['right'] for x in r), 'both', sum(x['both'] for x in r), flush=True)
