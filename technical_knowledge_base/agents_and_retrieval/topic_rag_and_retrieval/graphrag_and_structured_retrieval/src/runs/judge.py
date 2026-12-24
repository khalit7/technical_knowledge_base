"""Two answers side by side, both orders. judge.py claude <a> <b> | wren <a> <b> | same   (claude: frontier.py; wren: the server; same: each graph answer against itself, 20 calls)
Writes <BIG>/gen/judge.<who>.<a>.<b>.json: for each question the letters given in order ab and ba."""
import json, re, sys; import graph as G; from graph import BIG
P = """Two answers to the same question about a library of biomedical abstracts follow. The people who asked have not read the library.

Question: {q}

Answer A:
{a}

Answer B:
{b}

Compare them in two respects.
1. Coverage: which answer covers more of the different things that the question asks about, in useful detail?
2. Directness: which answer answers the question more clearly and to the point?
Reply with two lines and nothing else, each with A, B or tie:
coverage: ...
directness: ..."""
def load(arm): return [x['answer'] for x in json.load(open(f'{BIG}/gen/whole.{arm}.json'))]
def read(t): o = {}; [o.setdefault(m[0].lower(), m[1].lower()) for m in re.findall(r'(coverage|directness)\W*\s*(A|B|tie)\b', t, re.I)]; assert set(o) == {'coverage', 'directness'}, t; return o
if __name__ == '__main__':
    who = sys.argv[1]; a, b = sys.argv[2:4] if who != 'same' else ('graph', 'graph'); q = json.load(open('out/questions.json'))['questions']; A, B = load(a), load(b); n = 20 if who == 'same' else len(q)
    jobs = [((i, o), P.format(q=q[i], a=(A if o == 'ab' else B)[i], b=(B if o == 'ab' else A)[i])) for i in range(n) for o in (('ab',) if who == 'same' else ('ab', 'ba'))]
    if who == 'wren': r = {k: v['text'] for k, v in G.many(jobs, 30).items()}
    else:
        from frontier import ask; from concurrent.futures import ThreadPoolExecutor
        with ThreadPoolExecutor(4) as ex: r = dict(zip([k for k, _ in jobs], ex.map(lambda j: ask(j[1]), jobs)))
    out = [{o: read(r[i, o]) for o in ('ab', 'ba') if (i, o) in r} for i in range(n)]; json.dump(out, open(f'{BIG}/gen/judge.{who}.{a}.{b}.json', 'w'), indent=1); print(who, a, b, len(r))
    for c in ('coverage', 'directness'): print(c, {o: {x: sum(y[o][c] == x for y in out if o in y) for x in ('a', 'b', 'tie')} for o in ('ab', 'ba')})
