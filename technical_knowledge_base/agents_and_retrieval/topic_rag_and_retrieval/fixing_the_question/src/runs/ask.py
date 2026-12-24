"""The prompts of this lesson. Usage: python -B ask.py read | count.  read: small sets that are not counted, to read what the prompts give; count: the sets of PLAN.md."""
from common import *
# HyDE's published prompts for SciFact and for web questions (2212.10496, appendix A.1), word for word, and one sentence of ours: without it wren writes 400 tokens and begins with "Certainly. Here is a passage"
ONE = ' Write one paragraph of about 120 words, as it might stand in an abstract, and nothing else.'
HYDE = 'Please write a scientific paper passage to support/refute the claim.' + ONE + '\nClaim: {q}\nPassage:'
HYDE_Q = 'Please write a passage to answer the question.' + ONE + '\nQuestion: {q}\nPassage:'
REWRITE = ('Rewrite this {what} so that a search over scientific abstracts finds the study it is about. Use the words that a scientist would use in an abstract, and write abbreviations out in full. '
           'Keep the meaning. Answer with the rewritten {what} only.\n\n{What}: {q}')
WORDINGS = 'Write three other wordings of this {what}, each with different words, as they might stand in scientific abstracts. Keep the meaning. One wording on each line, nothing else.\n\n{What}: {q}'
FOLLOW = ('Below are the messages of a conversation so far, and a new question. Rewrite the new question so that somebody who has not read the conversation can understand it: '
          'say whom or what it is about, by name, wherever the question only says "he", "it", "there" or nothing at all. Change nothing else, and do not answer it. '
          'If it can already be understood alone, repeat it. Answer with the question only.\n\nMessages so far:\n{context}\n\nNew question: {q}')
SPLIT = ('To answer the question below, a reader needs two facts, each from another article. Write the two short questions that ask for these facts, one on each line, nothing else. Each is searched by itself, so name in it what it is about.\n\n'
         'Two examples.\nQuestion: Which is longer, the Rhine or the Elbe?\nHow long is the Rhine?\nHow long is the Elbe?\n\nQuestion: In which country was the director of the film Heat born?\nWho directed the film Heat?\nIn which country was the director of Heat born?\n\nNow this question. Use its own names, not those of the examples.\nQuestion: {q}\n')
FILTER = ('You turn a request to a library of research papers into a search. Each paper has the year and the month in which it was posted.\n'
          'Return only a JSON object with four keys: "query" (what to search for, without the words about dates), "from_year", "to_year", "month" (numbers). '
          'Use null for everything that the request does not mention.\n\n{today}Request: {q}')
NEED = ('A user asks you to check the scientific claim below. You can answer from memory, or first search a library of scientific abstracts, which takes time. '
        'Do you know this subject well enough to say from memory whether the claim is right? Answer with one word: "memory" or "search".\n\nClaim: {q}')
fill = lambda t, q, what='claim', **k: t.format(q=q, what=what, What=what.capitalize(), **k)
def claims(ids, text, what='claim', hyde=HYDE, tag=''):
    r = []
    for i in ids: q = text[i]; r += [dict(key=f'{tag}{k}|{i}', prompt=fill(t, q, what), max=m) for k, t, m in (('rewrite', REWRITE, 120), ('wordings', WORDINGS, 250), ('hyde', hyde, 300))]
    return r
def follow(qs): return [dict(key='follow|' + q['id'], prompt=fill(FOLLOW, q['question'], context='\n'.join('- ' + c for c in q['context'])), max=100) for q in qs]
def switched(Q):
    """section 3b: another conversation comes first, in the same chat"""
    o = list(range(len(Q))); random.Random(6).shuffle(o); before = {o[n]: Q[o[(n + 1) % len(o)]] for n in range(len(o))}
    return [dict(q, context=before[n]['context'] + [before[n]['question']] + q['context']) for n, q in enumerate(Q)]
def hotpot():
    """all 1,000 development questions whose paragraphs are in the world's library, in the world's order; the first 200 are the world's own"""
    import pandas as pd
    h = pd.read_parquet(W.path('raw', 'hotpotqa', 'distractor_validation.parquet')); order = list(range(len(h))); random.Random(0).shuffle(order)
    return [dict(id=r['id'], question=r['question'], answer=r['answer'], type=r['type'], gold=list(dict.fromkeys(r['supporting_facts']['title']))) for r in (h.iloc[i] for i in order[:1000])]
MONTHS = 'January February March April May June July August September October November December'.split()
def dated():
    """100 QASPER questions, each asked with five kinds of date; a paper's date is that of its arXiv number (1905.12345: May 2019). Another 20 questions for reading."""
    P, Q = W.qasper(); qs = [q for q in Q]; random.Random(12).shuffle(qs); out = []
    for n, q in enumerate(qs[:120]):
        y, m = 2000 + int(q['paper'][:2]), int(q['paper'][2:4]); t = q['question'].strip()
        for kind, x, today in (('no date', '', ''), ('year', f' Only papers from {y}.', ''), ('month', f' Only papers posted in {MONTHS[m - 1]} {y}.', ''), ('since', f' Only papers since {y}.', ''),
                               ('last year', ' Only papers from last year.', ''), ('last year, today given', ' Only papers from last year.', f'Today is 15 June {y + 1}.\n')):
            out.append(dict(key=f'filter|{kind}|{q["id"]}', prompt=fill(FILTER, t + x, today=today), max=200, n_=n, year=y, month=m, kind=kind, paper=q['paper'], request=t + x))
    return out
if __name__ == '__main__':
    s, S = sets(); F = json.load(open(BIG + '/followups.json')); H = hotpot(); D = dated(); how = sys.argv[1]
    if how == 'read':
        prompts('read', claims(S['read'][:25], s.claims) + follow(F['read'][:30]) + [dict(key='split|' + q['id'], prompt=fill(SPLIT, q['question']), max=120) for q in H[-50:][:30]] + [r for r in D if r['n_'] >= 100][:60] + [dict(key='need|' + i, prompt=fill(NEED, s.claims[i]), max=5) for i in S['read']])
    if how == 'switch': prompts('switched', follow(switched(F['count'])))
    if how == 'count':
        n = W.nfcorpus(); ids = S['300'] + S['260']
        prompts('scifact', claims(ids, s.claims)); prompts('nfcorpus', claims(n.test, n.claims, 'question', HYDE_Q))
        prompts('draws', [dict(key='hyde|' + i, prompt=fill(HYDE, s.claims[i]), max=300, n=8, temperature=.7, seed=1) for i in S['300']])
        prompts('followups', follow(F['count'])); prompts('split', [dict(key='split|' + q['id'], prompt=fill(SPLIT, q['question']), max=120) for q in H[:-50]]); prompts('filters', [r for r in D if r['n_'] < 100])
        prompts('need', [dict(key='need|' + i, prompt=fill(NEED, s.claims[i]), max=5) for i in S['300'] + S['260']])
        t = random.Random(3).sample(S['188'], 50); C = {r['key']: r for r in claims(t, s.claims)}
        for k in ('rewrite', 'wordings', 'hyde'): prompts(k + '_time', [C[f'{k}|{i}'] for i in t])
        prompts('follow_time', follow(F['count'][:50]))
