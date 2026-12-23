"""Writes numbers.json from by_hand.py and runs/*.json: {"about", "by_hand": {key: {lesson, sql, answer, how}}, "file", "sessions", "crash", "big"}. Needs no server.
The full plans stay in runs/big.json. Deterministic: run it twice, get the same bytes."""
import json, os
from by_hand import ASK, ENGINES, LOST, WIDE_ASK
HERE = os.path.dirname(os.path.abspath(__file__)); run = lambda n: json.load(open(f'{HERE}/runs/{n}.json'))


def dump(v, pad=0, deep=2):
    if isinstance(v, dict) and deep > 0: return '{\n' + ',\n'.join(' ' * (pad + 1) + json.dumps(k, ensure_ascii=False) + ': ' + dump(u, pad + 1, deep - 1) for k, u in v.items()) + '\n' + ' ' * pad + '}'
    return json.dumps(v, ensure_ascii=False)


def numbers():
    big = run('big'); drop = lambda d: {k: drop(v) if isinstance(v, dict) else v for k, v in d.items() if 'plan' not in k}
    return {'about': "Canonical numbers of the databases course's running world. Written by build_numbers.py; quote from here. by_hand is worked out again by other routes in check_world.py. pages = page visits, in memory or not. Times are rough. Plans as text: runs/big.json.",
            'by_hand': {k: {'lesson': n, 'sql': s, 'answer': a, 'how': h, **({'differs': ENGINES[k]} if k in ENGINES else {})} for k, n, s, a, h in ASK} | {k: {'lesson': 3, 'sql': s, 'answer': a, 'how': h} for k, s, a, h in WIDE_ASK} | {'lost_update': {'lesson': 9, 'answer': LOST, 'how': 'Karim has 90 credits, two requests cost 50 and 30'}},
            'file': {k: run('file_' + k) for k in ('grow', 'kill', 'two')}, 'sessions': run('sessions'), 'crash': run('crash'), 'big': drop(big), 'generated': {s: run('gen_' + s) for s in ('small', 'big')}}


if __name__ == '__main__': s = dump(numbers()) + '\n'; json.loads(s); open(HERE + '/numbers.json', 'w').write(s); print(len(s) // 1000, 'kB')
