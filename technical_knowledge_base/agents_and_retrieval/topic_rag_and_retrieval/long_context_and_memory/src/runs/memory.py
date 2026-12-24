"""Part E's jobs. `memory.py first`: the histories, the search, the summary jobs, and every reading that needs no summary. `memory.py second`: the readings of the summaries (after run.py M_sum). CPU."""
import common as C, json, random, re, sys, hashlib, os
W = C.W; d = [x for x in json.load(open(f'{C.BIG}/raw/longmemeval_s_cleaned.json')) if x['question_type'] in ('knowledge-update', 'single-session-user') and not x['question_id'].endswith('_abs')]; assert len(d) == 136
NOW = lambda x: x['question_type'] == 'knowledge-update' and not re.search(r"\b(previous|previously|before|earlier|initially|used to|when i just|first three months)\b", x['question'].lower())
r = random.Random(16); BUD = 24000; sha = lambda t: hashlib.sha256(t.encode()).hexdigest()[:16]
def talk(date, s): return f'--- Conversation of {date} ---\n' + '\n'.join(f"{'User' if t['role'] == 'user' else 'Assistant'}: {t['content'].strip()}" for t in s) + '\n\n'
def rounds(x):
    """[(date, position, text, holds evidence)]: one user message with the reply after it."""
    out = []
    for i, s in enumerate(x['S']):
        a = 0
        while a < len(s):
            b = a + 1
            while b < len(s) and s[b]['role'] != 'user': b += 1
            out.append({'date': x['D'][i], 'at': (i, a), 'text': '\n'.join(f"{'User' if t['role'] == 'user' else 'Assistant'}: {t['content'].strip()}" for t in s[a:b]), 'ev': any(t.get('has_answer') for t in s[a:b]), 'session': x['I'][i]}); a = b
    return out
def ask(x, head, body, rule=''): return f"{head}\n\n{body}Today is {x['question_date']}. The user now asks: {x['question']}\nAnswer the user in one short sentence, from what is written above. If it is not there, say that you do not know.{rule}"
RAW = 'Below are earlier conversations between a user and their assistant, with their dates, oldest first.'
def prep():
    ln = {}; cost = lambda t: ln.setdefault(sha(t), None) or ln.__setitem__(sha(t), C.n_tok(t)) or ln[sha(t)]
    for x in d:
        o = sorted(range(len(x['haystack_dates'])), key=lambda i: x['haystack_dates'][i]); x['S'] = [x['haystack_sessions'][i] for i in o]; x['D'] = [x['haystack_dates'][i] for i in o]; x['I'] = [x['haystack_session_ids'][i] for i in o]
        x['c'] = [cost(talk(a, b)) for a, b in zip(x['D'], x['S'])]; n = len(x['S']); keep = {i for i in range(n) if x['I'][i] in x['answer_session_ids']}; k = sum(x['c'][i] for i in keep); assert k < BUD
        for i in r.sample(range(n), n):
            if i not in keep and k + x['c'][i] <= BUD: keep.add(i); k += x['c'][i]
        x['short'] = sorted(keep); new, k = [], 0
        for i in reversed(range(n)):
            if k + x['c'][i] > BUD: break
            new.append(i); k += x['c'][i]
        x['newest'] = sorted(new)
def second(x, idx, S): return ''.join(f"--- {x['D'][i]} ---\n{S[sha(talk(x['D'][i], x['S'][i]))]}\n\n" for i in idx)
prep(); print('tokens of a full history', min(sum(x['c']) for x in d), max(sum(x['c']) for x in d), 'conversations', sum(len(x['S']) for x in d) / 136, 'short', sum(len(x['short']) for x in d) / 136)
if sys.argv[1] == 'first':
    import numpy as np
    seen = {}
    for x in d:
        for a, b in zip(x['D'], x['S']): t = talk(a, b); seen[sha(t)] = t
    ENC = {}; allr = {}
    for x in d:
        x['R'] = rounds(x)
        for q in x['R']: allr[sha(q['text'])] = q['text']
    print(len(seen), 'different conversations,', len(allr), 'different rounds', flush=True)
    m = W.encoder('minilm'); ks = sorted(allr, key=lambda k: len(allr[k])); V = dict(zip(ks, W.encode(m, [allr[k][:4000] for k in ks]))); QV = W.encode(m, [x['question'] for x in d])
    J, info = [], {}
    for x, v in zip(d, QV):
        def search(R, k):
            ids = [str(i) for i in range(len(R))]; bm = W.BM25({i: R[int(i)]['text'] for i in ids}); Y = np.stack([V[sha(q['text'])] for q in R])
            return [R[int(i)] for i, _ in W.rrf([[i for i, _ in bm.search(x['question'], 1000)], [i for i, _ in W.search(v[None], Y, ids)[0]]])[:k]]
        full = search(x['R'], 5); sh = search([q for q in x['R'] if q['at'][0] in x['short']], 5); T = lambda l: sorted(l, key=lambda q: q['at']); show = lambda l: ''.join(f"--- {q['date']} ---\n{q['text']}\n\n" for q in l); q = x['question_id']
        PIECES = 'Below are pieces of earlier conversations between a user and their assistant, with their dates, oldest first.'
        add = lambda how, p: J.append({'key': f'{q}|{how}', 'prompt': p, 'new': 90})
        add('nothing', f"A user asks their assistant: {x['question']}\nAnswer the user in one short sentence. If you cannot know it, say that you do not know."); add('short everything', ask(x, RAW, ''.join(talk(x['D'][i], x['S'][i]) for i in x['short'])))
        add('short pieces', ask(x, PIECES, show(T(sh)))); add('full newest', ask(x, RAW, ''.join(talk(x['D'][i], x['S'][i]) for i in x['newest']))); add('full pieces', ask(x, PIECES, show(T(full))))
        add('full pieces, no dates', ask(x, 'Below are pieces of earlier conversations between a user and their assistant.', ''.join(f"---\n{z['text']}\n\n" for z in full)))
        add('full pieces, rule', ask(x, PIECES, show(T(full)), ' If the user said different things at different times, the latest one counts.'))
        ev = [z['at'] for z in x['R'] if z['ev']]; evs = sorted({a for a, _ in ev}); got = lambda l: sorted({z['at'][0] for z in l if z['ev']})
        info[q] = {'type': x['question_type'], 'now': bool(NOW(x)), 'question': x['question'], 'answer': str(x['answer']), 'evidence conversations': evs, 'dates': [x['D'][i] for i in evs], 'found short': got(sh), 'found full': got(full), 'order full': [list(z['at']) for z in full], 'in newest': [i for i in evs if i in x['newest']], 'tokens full': sum(x['c']), 'conversations': len(x['S']), 'evidence': [z['text'][:1500] for z in x['R'] if z['ev']]}
    C.save('M', J); json.dump(info, open(f'{C.BIG}/memory_info.json', 'w'), ensure_ascii=False)
    ask1 = lambda t: f'{t}Write down what this conversation tells about the user: facts, numbers, plans, things they own or did, what changed. One short line for each, at most ten lines, no introduction. Leave out general knowledge and the assistant\'s advice.'
    C.save('M_sum', [{'key': k, 'prompt': ask1(t), 'new': 260} for k, t in seen.items()])
else:
    S = {k: v['answer'] for k, v in C.answers('M_sum').items()}; HEAD = 'Below are notes about a user, taken from earlier conversations, with their dates, oldest first.'
    C.save('M_notes', [{'key': f"{x['question_id']}|{n} summaries", 'prompt': ask(x, HEAD, second(x, idx, S)), 'new': 90} for x in d for n, idx in (('short', x['short']), ('full', range(len(x['S']))))])
