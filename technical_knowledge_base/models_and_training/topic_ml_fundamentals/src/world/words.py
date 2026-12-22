"""The words of the messages: a generator with a small vocabulary where word order decides, and pairs of messages about the same problem.

    from words import make_messages, make_pairs, TWINS, vocabulary, encode
    M = make_messages(4000, seed=0)     # dicts: text, urgent, kind ('easy', 'twin', 'history')
    P = make_pairs(1500, seed=0)        # dicts: problem, topic, a, b (two wordings of one problem)

Lower case, words and commas separated by spaces: text.split() is the tokeniser. 'urgent' means: needs an answer today.
easy     the words alone tell ("the parcel never came , please help today" / "the parcel came , thank you").
twin     two messages with exactly the same words in another order and opposite answers: a bag of words cannot tell them apart.
history  a list of what happened to the order; only the last event counts. Here even the bag of neighbouring word pairs is the same for both orders.
python words.py writes 4,000 messages and 2,000 pairs to the data folder and prints examples."""
import json, os, sys
import numpy as np

THINGS = ['parcel', 'jacket', 'boots', 'scarf', 'lamp', 'watch']
OPEN = ['', '', 'hello ,', 'good morning ,', 'dear shop ,', 'hi there ,']
NAMES = ['maya', 'paul', 'elif', 'jonas', 'sofia', 'hugo', 'rosa']
CLOSE = ['', '', 'best wishes , {n}', 'yours , {n}', 'this is {n}']
EASY = {1: ['the {x} never came , please help today', 'my {x} is broken , i need it now', 'i paid twice , please help today', 'my refund never came , please call today', 'i cannot log in , i need help now'],
        0: ['the {x} came , thank you', 'my refund came , thank you', 'i love the {x} , great shop', 'when do you open', 'which colours has the {x}']}
# (needs an answer today, does not): the same words, another order
TWINS = [('it is urgent , not a question', 'it is a question , not urgent'),
         ('please call today , do not wait', 'please wait , do not call today'),
         ('i am angry , not happy', 'i am happy , not angry'),
         ('i was calm , now i am worried', 'i was worried , now i am calm'),
         ('the {x} is broken , it was fine', 'the {x} was broken , it is fine'),
         ('first it was here , now the {x} is late', 'first the {x} was late , now it is here'),
         ('the login did work before , it does not now', 'the login did not work before , it does now')]
GOOD, BAD = ['found', 'repaired', 'delivered'], ['lost', 'damaged', 'delayed']
NEUTRAL = ['packed', 'sent', 'checked', 'weighed']
FILLER = ['the', 'shop', 'is', 'on', 'my', 'street', 'and', 'i', 'like', 'it', 'there', 'you', 'have', 'nice', 'colours']
PROBLEMS = {'delivery': {'parcel is late': ['my {x} is late', 'still waiting for the {x}', 'the {x} has not arrived yet', 'where is my order'],
                         'wrong address': ['you have the wrong address', 'i moved to another street', 'please change where it goes', 'the driver went to my old house']},
            'refund': {'refund missing': ['my refund never came', 'i have not got my money back', 'you still owe me for the {x}', 'the bank shows no payment from you'],
                       'charged twice': ['i paid twice', 'you took the money two times', 'there are two charges on my card', 'one order but a double bill']},
            'login': {'cannot log in': ['i cannot log in', 'my password does not work', 'the site locks me out', 'the account page says no']},
            'damaged': {'arrived broken': ['the {x} is broken', 'my {x} came in pieces', 'there is a crack in it', 'it does not work'],
                        'wrong item': ['this is not what i ordered', 'you sent another colour', 'i got the wrong {x}', 'not the one i ordered']},
            'praise': {'thanks': ['i love the {x}', 'great shop , thank you', 'very happy with it', 'best {x} i ever had']}}


def fill(r, text):
    return text.replace('{x}', str(r.choice(THINGS))).replace('{n}', str(r.choice(NAMES)))


def wrap(r, core):
    o, c = str(r.choice(OPEN)), str(r.choice(CLOSE)); return (o + ' ' if o else '') + core + (' . ' + c if c else '')


def history(r, urgent):
    """'so far , sent , lost , found , that is all': urgent if the last event is a bad one. The twin is the same list with its good and bad event exchanged."""
    g, b = str(r.choice(GOOD)), str(r.choice(BAD)); mid = list(r.choice(NEUTRAL, int(r.integers(1, 4)), replace=False)); k = int(r.integers(0, len(mid) + 1)); a, z = (g, b) if urgent else (b, g)
    return 'so far , ' + ' , '.join([*map(str, mid[:k]), a, *map(str, mid[k:]), z]) + ' , that is all'


def make_messages(n=4000, seed=0, shares=(0.35, 0.45, 0.20)):
    r = np.random.default_rng([13, seed]); out = []
    for _ in range(n):
        kind = str(r.choice(['easy', 'twin', 'history'], p=shares)); u = int(r.integers(0, 2))
        core = r.choice(EASY[u]) if kind == 'easy' else TWINS[int(r.integers(len(TWINS)))][1 - u] if kind == 'twin' else history(r, u)
        out.append(dict(text=fill(r, wrap(r, str(core))), urgent=u, kind=kind))
    return out


def named_pairs():
    """The named set: each twin with 'parcel' in its place, and one history. (urgent text, not urgent text)"""
    return [(a.replace('{x}', 'parcel'), b.replace('{x}', 'parcel')) for a, b in TWINS] + [('so far , sent , found , checked , lost , that is all', 'so far , sent , lost , checked , found , that is all')]


def make_long(n, filler, seed=0):
    """A test of memory: the first word, 'urgent' or 'calm', is the answer; then as many filler words as asked."""
    r = np.random.default_rng([17, seed]); u = r.integers(0, 2, n)
    return [dict(text=' '.join([['calm', 'urgent'][k], *map(str, r.choice(FILLER, filler))]), urgent=int(k), kind='long') for k in u]


def make_pairs(n=2000, seed=0, wordings=None):
    """Two different wordings of the same problem. wordings: which pairs of wording numbers are allowed (default: any two different ones)."""
    r = np.random.default_rng([19, seed]); P = [(t, p, w) for t, d in PROBLEMS.items() for p, w in d.items()]; out = []; allowed = wordings or [(i, j) for i in range(4) for j in range(4) if i != j]
    for _ in range(n):
        t, p, w = P[int(r.integers(len(P)))]; i, j = allowed[int(r.integers(len(allowed)))]; out.append(dict(topic=t, problem=p, a=fill(r, w[i]), b=fill(r, w[j]), wording=[i, j]))
    return out


def vocabulary():
    """Every word the generator can write, in alphabetical order; number 0 is kept for padding."""
    text = [*THINGS, *OPEN, *NAMES, *CLOSE, *EASY[0], *EASY[1], *[t for p in TWINS for t in p], *GOOD, *BAD, *NEUTRAL, *FILLER, 'calm urgent so far that is all .', *[w for d in PROBLEMS.values() for q in d.values() for w in q]]
    return ['<pad>'] + sorted({w for t in text for w in t.split() if '{' not in w})


def encode(texts, vocab=None):
    ix = {w: i for i, w in enumerate(vocab or vocabulary())}; n = max(len(t.split()) for t in texts); return np.array([[ix[w] for w in t.split()] + [0] * (n - len(t.split())) for t in texts])


def bag(E, size):
    B = np.zeros((len(E), size)); np.add.at(B, (np.repeat(np.arange(len(E)), E.shape[1]), E.ravel()), 1); B[:, 0] = 0; return B


if __name__ == '__main__':
    d = os.path.expanduser('~/kb_data/mlf/world'); os.makedirs(d, exist_ok=True); M, P = make_messages(), make_pairs(); print(len(vocabulary()) - 1, 'words;', len({m['text'] for m in M}), 'different texts of', len(M))
    for n, v in (('messages.jsonl', M), ('pairs.jsonl', P)):
        open(os.path.join(d, n), 'w').write('\n'.join(json.dumps(m) for m in v) + '\n')
    for m in M[:12]: print(m['urgent'], m['kind'], '|', m['text'])
    for p in P[:5]: print(p['problem'], '|', p['a'], '|', p['b'])
