"""Section 2's example and the months of the 281 papers. Writes out/follow_example.json and out/months.json"""
from common import *
F = json.load(open(BIG + '/followups.json')); P = json.load(open(BIG + '/followups_places.json')); n = next(i for i, q in enumerate(F['count']) if q['question'] == 'When did he die' and 'Coward' in q['context'][0]); q = F['count'][n]; h = lambda k: [F['chunks'][int(d)]['head'] for d in P['top3'][k][n]]
write('follow_example', {'context': q['context'], 'question': q['question'], 'wren': answers('followups')['follow|' + q['id']], 'after a change of subject': answers('switched')['follow|' + q['id']], 'gold': F['chunks'][q['gold']]['head'], 'answer': q['answer'], 'place': {k: v['merged'][n] for k, v in P['place'].items() if k != 'section'}, 'top': {k: h(k) for k in ('alone', 'wren')}})
write('months', sorted([2000 + int(p['id'][:2]), int(p['id'][2:4])] for p in W.qasper()[0]))
