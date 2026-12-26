"""The live box, worked out by the page's two readers in Python for every possible cut of the recorded bytes: python3 box.py  writes out/box.json. check_lesson.mjs compares the page's JavaScript with it."""
import itertools, json, os
from sse import fields
H = os.path.dirname(os.path.realpath(__file__)); run = json.load(open(H + '/out/bytes.json'))['runs'][0]
E = [p.split('\r\n', 1)[1][:-2] for p in (r[2] for r in run[1:]) if '\r\n' in p and 'event' in p]; TEXT = E[0] + E[3] + E[5]    # the first and the fourth word piece, and the done event
def wrong(reads):                                    # ask_wrong.py: every read is taken for whole lines
    got = []
    for new in reads:
        for line in new.split('\n'):
            if line.startswith('data: '):
                try: got.append(json.loads(line[6:]).get('text', ''))
                except ValueError: return got + ['ERROR']
    return got
def right(reads):                                    # ask_right.py: keep what is not used yet, cut at the empty line
    got, rest = [], ''
    for new in reads:
        rest = (rest + new).replace('\r\n', '\n')
        while '\n\n' in rest:
            event, rest = rest.split('\n\n', 1); field = fields(event)
            if 'data' in field: got.append(json.loads(field['data']).get('text', ''))
    return got
def cut(*at): c = [0, *at, len(TEXT)]; return [TEXT[a:b] for a, b in zip(c, c[1:])]
if __name__ == '__main__':
    whole = ['The', ' blue', '']; n = len(TEXT); one = [wrong(cut(i)) for i in range(1, n)]; assert wrong([TEXT]) == right([TEXT]) == whole
    assert all(right(cut(i)) == whole for i in range(1, n)); pairs = [right(cut(a, b)) == whole for a, b in itertools.combinations(range(1, n), 2)]; assert all(pairs)
    kind = ['error' if 'ERROR' in o else 'fine' if o == whole else 'missing' for o in one]
    d = dict(text=TEXT, one=one, count={k: kind.count(k) for k in ('fine', 'missing', 'error')}, cuts=n - 1, pairs=len(pairs)); json.dump(d, open(H + '/out/box.json', 'w'), indent=1); print(n, d['count'], d['pairs'])
    print({k: [i for i, x in enumerate(kind, 1) if x == k] for k in ('missing', 'error')})
