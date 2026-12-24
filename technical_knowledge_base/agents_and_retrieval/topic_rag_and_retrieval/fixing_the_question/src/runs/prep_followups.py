"""The follow-up questions: QReCC's conversations (Apple, CC BY-SA 3.0; its rewrites written by people, most of them CANARD's) matched to QuAC's validation file (CC BY-SA 4.0), which marks where in a Wikipedia section each answer stands.
Library: QuAC's 1,000 sections, cut between sentences into chunks of at most 200 tokens (MiniLM's), page and section title in front. One follow-up is drawn for each conversation, so the questions are independent.
Writes <BIG>/followups.json: chunks, and for each question its conversation so far, the follow-up, the person's rewrite, the chunk with the answer."""
import collections
from common import *
from transformers import AutoTokenizer
n = lambda s: ' '.join(s.lower().split()).strip(' ?.'); e = W.EMBEDDERS['minilm']; tok = AutoTokenizer.from_pretrained(W.snapshot(e['repo'], e['rev'])); size = lambda t: len(tok(t, add_special_tokens=False)['input_ids'])
V = json.load(open(BIG + '/quac/val.json'))['data']; chunks, at, inv, D = [], {}, collections.defaultdict(set), {}
for v in V:
    p = v['paragraphs'][0]; D[p['id']] = (v, p); T = p['context']; cuts = [0] + [m.end() for m in re.finditer(r'[.!?]["\')]*\s+(?=[A-Z0-9"\'(\[])', T)] + [len(T)]; cur = 0
    for a, b in zip(cuts[1:], cuts[2:] + [None]):
        if b is None or size(T[cur:b]) > 200: chunks.append({'doc': p['id'], 'start': cur, 'end': a, 'head': f"{v['title']}, {v['section_title']}", 'text': T[cur:a].strip()}); cur = a
    at[p['id']] = [i for i, c in enumerate(chunks) if c['doc'] == p['id']]; assert chunks[-1]['end'] == len(T) and ''.join(T[chunks[i]['start']:chunks[i]['end']] for i in at[p['id']]) == T
    for i, q in enumerate(p['qas']): inv[n(q['question'])].add((p['id'], i))
rows = [r | {'f': f} for f in ('train', 'test') for r in json.load(open(f'{BIG}/qrecc/qrecc_{f}.json')) if r['Conversation_source'] == 'quac']; conv = collections.defaultdict(list)
for r in rows: conv[(r['f'], r['Conversation_no'])].append(r)
cand = collections.defaultdict(list); matched = 0; count = collections.Counter()
for k, rs in sorted(conv.items()):
    c = collections.Counter(d for r in rs for d in {x[0] for x in inv.get(n(r['Question']), ())})
    if not c or c.most_common(1)[0][1] < max(3, .6 * len(rs)): continue
    d = c.most_common(1)[0][0]; matched += 1; qas = D[d][1]['qas']
    for r in rs:
        hit = [q for q in qas if n(q['question']) == n(r['Question'])]; count['turns'] += 1
        if r['Turn_no'] < 2 or not r['Context']: count['first turn'] += 1; continue
        if len(hit) != 1: count['wording changed or asked twice'] += 1; continue
        a = hit[0]['orig_answer']
        if a['text'] == 'CANNOTANSWER': count['no answer in the section'] += 1; continue
        g = [i for i in at[d] if chunks[i]['start'] <= a['answer_start'] < chunks[i]['end']]; assert len(g) == 1
        count['usable'] += 1; cand[d].append({'id': f"{k[0]}-{k[1]}-{r['Turn_no']}", 'doc': d, 'turn': r['Turn_no'], 'context': r['Context'], 'question': r['Question'].strip(), 'person': r['Rewrite'].strip(), 'gold': g[0], 'answer': a['text']})
rnd = random.Random(12); docs = sorted(cand); rnd.shuffle(docs); qs = [rnd.choice(cand[d]) for d in docs]; allq = [q for d in docs for q in cand[d]]
json.dump({'chunks': chunks, 'read': qs[:60], 'count': qs[60:]}, open(BIG + '/followups.json', 'w'), ensure_ascii=False)
write('followups_data', {'sections': len(V), 'chunks': len(chunks), 'conversations matched': matched, 'turns': dict(count), 'conversations with a usable follow-up': len(qs), 'read while writing the prompt': 60, 'counted': len(qs) - 60, 'usable follow-ups that the person left word for word': round(float(np.mean([n(q['question']) == n(q['person']) for q in allq])), 4), 'usable follow-ups': len(allq)})
print(read('followups_data')); [print(q['context'], '\n  Q', q['question'], '\n  P', q['person'], '\n  A', q['answer'][:80]) for q in qs[:12]]
