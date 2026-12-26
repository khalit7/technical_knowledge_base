"""The numbers written by hand in the text against the recorded runs (out/*.json) and plain arithmetic.  python3 lesson12/check_numbers.py"""
import collections, html, json, os, re, statistics
H = os.path.dirname(os.path.realpath(__file__)); D = lambda n: json.load(open(f'{H}/out/{n}.json')); med = statistics.median
t = re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', '', re.sub(r'<(script|style)\b.*?</\1>', ' ', open(H + '/../../index.html').read(), flags=re.S)))); bad = []
def ok(name, cond, *phrases):
    miss = [p for p in phrases if p not in t]; print('ok  ' if cond and not miss else 'BAD ', name, *miss); (cond and not miss) or bad.append(name)
W, C, Z, DL, E, F, PR, CO, PI = (D(k) for k in ('wire', 'contracts', 'sizes', 'deadline', 'errors', 'first', 'programs', 'copies', 'pieces'))
Q = 'What colour is the sky?'; J = '{"question":"' + Q + '"}'
ok('bytes of the question', len(Q) == 23 and len(J) == 38 and len('{"question":"') == 13 and Z['question'] == [25, 38] and 0x0a == 1 * 8 + 2 and 0x17 == 23 and 0x12 == 18 == 2 * 8 + 2, '25 bytes instead of 38', '15 characters around them')
ok('sizes', round(Z['floats'][1] / 1000, 1) == 13.7 and Z['floats'][0] == 4 * 1000 + 3 and Z['text'] == [10003, 10015], 'nearly 14 characters')
ok('contracts', all(C[k]['sent'].endswith(e) for k, e in (('2 to 2', '3f 10 03'), ('1 to 2', '3f'), ('2 to 1', '3f 10 03'), ('3 to 2', '3f 10 01'), ('3 to 2, not set', '3f'))) and C['3 to 2']['answer'] == 'The' and C['2 to 2']['answer'] == 'The sky is' and C['2 to 1']['log'] == 'wrote all 5 pieces')
fr = [f for f in W['two asks']['frames'] if f[3] in ('HEADERS', 'DATA')]
ok('frames of a call', [f[5] for f in fr[:5]] == [223, 30, 78, 30, 30] and fr[5][5] == 9 and fr[5][3] == 'HEADERS' and fr[5][1] == 'client', '223 bytes here', 'shrank to 9 bytes', '9 + 30')
ok('2010m', dict(fr[0][6])['grpc-timeout'] == '2010m' and {'270m'} == {dict(f[6])['grpc-timeout'] for f in PR['frames'] if f[3] == 'HEADERS' and f[1] == 'client'}, '2010m', '270m')
ok('answer bytes', fr[3][6].startswith('00 00 00 00 19 0a 10') and fr[3][6].endswith('12 05 6d 6f 64 65 6c') and 2 + 16 + 2 + 5 == 25, '2 + 16 + 2 + 5 = 25')
ok('unknown function', [dict(f[6]).get('grpc-status') for f in W['unknown']['frames'] if f[1] == 'server' and f[3] == 'HEADERS'] == ['12'] and [dict(f[6]).get(':status') for f in W['unknown']['frames'] if f[1] == 'server' and f[3] == 'HEADERS'] == ['200'])
ok('first piece on the line', [f[6] for f in W['pieces']['frames'] if f[1] == 'server' and f[3] == 'DATA'][0] == '00 00 00 00 05 0a 03 54 68 65')
first, last = [r[0][0] for r in PI['pieces']], [r[-1][0] for r in PI['pieces']]
ok('pieces', (round(min(first)), round(max(first)), round(min(last)), round(max(last))) == (201, 203, 401, 403) and round(med(PI['ask'])) == 401, 'after 201 to 203 ms, the last after 401 to 403')
ok('deadline 270', round(med(r['ms'] for r in DL['270'])) == 272 and {r['model'] for r in DL['270']} == {'stopped after 2 pieces'}, 'after 272 ms')
ok('chain', {(r['checker'], r['model']) for r in DL['pass_on']} == {('left 330 ms', 'stopped after 3 pieces')} and {r['model'] for r in DL['alone']} == {'wrote all 5 pieces'} and {r['checker'] for r in DL['from the laptop']} == {'left 330 ms'} and len(DL['alone']) == len(DL['pass_on']) == 5, '430 - 100 = 330', '500 - 100 - 120 = 280')
tog = lambda k: [collections.Counter(x[1] for x in r) for r in CO[k + ', together']['runs']]; four = {'model': 4, 'model2': 4, 'model3': 4}
ok('copies', all(c == {'model': 12} for c in tog('three addresses, nothing said')) and all(c == four for k in ('three addresses, round_robin', 'balancer per call', 'balancer per connection, a new channel each') for c in tog(k)))
c = [next(iter(x)) for x in tog('balancer per connection')]; ok('next copy each run', c == ['model', 'model2', 'model3', 'model', 'model2'] and all(len(x) == 1 for x in tog('balancer per connection')), 'went to the next copy')
ok('45 seconds', abs(E['silence, 45 s']['ms'] - 20000) < 50 and E['silence, 45 s']['code'] == 'UNAVAILABLE' and all(len(x) == 1 for x in tog('balancer per connection, round_robin')), 'it got UNAVAILABLE after 20', '12, 0, 0 again')
ok('errors', max(x['ms'] for x in E['nobody']) < 1 and E['dies']['code'] == 'UNAVAILABLE' and E['dies']['model'] == 'the answer is written' and 2000 < E['silence']['ms'] < 2010 and E['silence']['code'] == 'DEADLINE_EXCEEDED', 'under 1 ms', 'after its 2 seconds')
ok('varint', 300 == 2 * 128 + 44 and 44 + 128 == 172 == 0xac and Z['numbers']['a=300'] == '08 ac 02' and Z['numbers']['a=-1'].count('ff') == 9, '300 = 2 × 128 + 44')
ok('programs', PR['copies'].strip() == "{'model': 12}" and "'model2': 4" in PR['copies round_robin'] and F['ask'].strip() == 'The sky is blue.')
print('problems', len(bad)); raise SystemExit(bool(bad))
