"""Step 2. The two guests that need shaping, written to $RAGW/guests: HotpotQA (the same 200 questions and 9,760 paragraphs as ../data) and QASPER (the same 892 questions).
Fails if the question ids differ from ../data/ids. Usage: $P guests.py"""
import os, json, random
import pandas as pd, ragw as W
os.makedirs(W.path('guests'), exist_ok=True); ids = lambda n: open(f'{W.HERE}/../data/ids/{n}.txt').read().split()
def dump(name, rows):
    with open(W.path('guests', name), 'w') as f: f.writelines(json.dumps(r, ensure_ascii=False) + '\n' for r in rows)
# HotpotQA, distractor development set: rows shuffled with seed 0; the first 200 are the questions, the first 1,000 give the paragraphs
h = pd.read_parquet(W.path('raw', 'hotpotqa', 'distractor_validation.parquet')); order = list(range(len(h))); random.Random(0).shuffle(order); qs, par = [], {}
for n, i in enumerate(order[:1000]):
    r = h.iloc[i]
    for t, ss in zip(r['context']['title'], r['context']['sentences']): par.setdefault(t, {'title': t, 'text': ''.join(ss).strip(), 'sentences': list(ss)})
    if n < 200: f = r['supporting_facts']; qs.append({'id': r['id'], 'question': r['question'], 'answer': r['answer'], 'type': r['type'], 'gold': list(dict.fromkeys(f['title'])), 'facts': [[t, int(s)] for t, s in zip(f['title'], f['sent_id'])]})
assert sorted(q['id'] for q in qs) == sorted(ids('hotpotqa_200_qids')) and all(t in par for q in qs for t in q['gold']) and len(par) == 9760, len(par)
dump('hotpot_questions.jsonl', qs); dump('hotpot_paragraphs.jsonl', par.values())
# QASPER, development set: the paper as one text; evidence found by exact match of the annotators' paragraphs
papers, questions = [], []; count = dict(questions=0, unanswerable=0, no_text_evidence=0)
for _, r in pd.read_parquet(W.path('raw', 'qasper', 'validation.parquet')).iterrows():
    text, spans = r['title'].strip(), []
    def add(section, paragraphs):
        global text
        for p in paragraphs:
            p = p.strip()
            if p: text += '\n\n'; spans.append({'section': section, 'start': len(text), 'end': len(text) + len(p)}); text += p
    if r['abstract'].strip(): text += '\n\n## Abstract'; add('Abstract', [r['abstract']])
    for name, ps in zip(r['full_text']['section_name'], r['full_text']['paragraphs']):
        if name: text += '\n\n## ' + name
        add(name or '', ps)
    papers.append({'id': r['id'], 'title': r['title'], 'text': text, 'paragraphs': spans}); q = r['qas']
    for qid, question, ans in zip(q['question_id'], q['question'], q['answers']):
        count['questions'] += 1; answers, ev = [], {}
        for a in ans['answer']:
            if a['unanswerable']: continue
            answers.append(a['free_form_answer'] or ', '.join(a['extractive_spans']) or ('Yes' if a['yes_no'] else 'No'))
            for e in a['evidence']:
                at = text.find(e.strip()) if e.strip() and not e.startswith('FLOAT SELECTED') else -1
                if at >= 0: ev[at] = {'start': at, 'end': at + len(e.strip())}
        if not answers: count['unanswerable'] += 1
        elif not ev: count['no_text_evidence'] += 1
        else: questions.append({'id': qid, 'paper': r['id'], 'question': question, 'answers': answers, 'evidence': [ev[k] for k in sorted(ev)]})
want, got = set(ids('qasper_dev_qids')), {q['id'] for q in questions}
print('QASPER', len(papers), 'papers,', len(got), 'questions; only in ../data', len(want - got), 'only here', len(got - want), count)
assert len(papers) == 281 and want == got
dump('qasper_papers.jsonl', papers); dump('qasper_questions.jsonl', questions)
nf, sf = W.nfcorpus(), W.scifact()
assert set(nf.test) == set(ids('nfcorpus_test_qids')) and set(sf.test) == set(ids('scifact_test_qids'))
from collections import Counter
W.write('sets', {
 'scifact': {'documents': len(sf.docs), 'test claims': len(sf.test), 'train claims': len(sf.train), 'answerable': len(sf.answerable), 'labels': dict(Counter(map(sf.label, sf.test))), 'marked pairs, test': sum(len(sf.rel[q]) for q in sf.test), 'marked per claim': dict(sorted(Counter(len(sf.rel[q]) for q in sf.test).items())),
             'train answerable': sum(sf.label(q) != 'NEI' for q in sf.train), 'mean words per document (after stopwords)': round(W.BM25(sf.texts).avg, 2), 'median characters per document': int(pd.Series([len(t) for t in sf.texts.values()]).median())},
 'nfcorpus': {'documents': len(nf.docs), 'test questions': len(nf.test), 'marked per question, mean': round(sum(len(nf.rel[q]) for q in nf.test) / len(nf.test), 1), 'grades': dict(Counter(g for q in nf.test for g in nf.rel[q].values()))},
 'hotpot': {'questions': len(qs), 'types': dict(Counter(q['type'] for q in qs)), 'paragraphs': len(par)},
 'qasper': {'papers': len(papers), 'questions': len(questions), 'dropped': count, 'median characters per paper': int(pd.Series([len(p['text']) for p in papers]).median()), 'questions by evidence passages': dict(sorted(Counter(min(len(q['evidence']), 5) for q in questions).items()))}})
