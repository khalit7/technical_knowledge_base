"""Lesson 11: the papers, the questions with their marked sentences, the ways to cut, and the score. No model in here.

Every length is counted in word pieces of MiniLM and bge-small (they share one vocabulary), without [CLS] and [SEP].
A chunk is (start, end), two character positions in the paper's text."""
import bisect, json, os, random, re, sys
from functools import lru_cache
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE + '/../../../src/world')
import ragw as W
BIG = os.path.expanduser('~/kb_data/rag/l11'); os.makedirs(BIG, exist_ok=True)

@lru_cache(None)
def tokenizer():
    from transformers import AutoTokenizer
    e = W.EMBEDDERS['minilm']; t = AutoTokenizer.from_pretrained(W.snapshot(e['repo'], e['rev'])); t.model_max_length = 10**9; return t
SENT = re.compile(r'(?<=[.!?])\s+(?=[A-Z0-9\[(])')
class Paper:
    def __init__(s, p):
        s.id, s.title, s.text = p['id'], p['title'], p['text']; s.paragraphs = [(x['start'], x['end'], x['section']) for x in p['paragraphs']]
        o = tokenizer()(s.text, add_special_tokens=False, return_offsets_mapping=True)['offset_mapping']; s.a = [x for x, _ in o]; s.b = [y for _, y in o]; s.n = len(o)
    def tokens(s, a, b): return bisect.bisect_left(s.a, b) - bisect.bisect_left(s.a, a)
    def sentences(s, a, b):
        out, x = [], a
        for m in SENT.finditer(s.text[a:b]):
            if a + m.start() > x: out.append((x, a + m.start()))
            x = a + m.end()
        return out + ([(x, b)] if b > x else [])
    def section(s, a):
        """The heading above character a."""
        i = bisect.bisect_right([p[0] for p in s.paragraphs], a) - 1; return s.paragraphs[max(i, 0)][2]

# ---------------------------------------------------------------- the ways to cut
def windows(p, n, overlap=0):
    """Every n tokens, wherever that falls."""
    out, i = [], 0
    while i < p.n:
        j = min(i + n, p.n); out.append((p.a[i], p.b[j - 1]))
        if j == p.n: break
        i = j - overlap
    return out
def pack(p, units, n):
    """Neighbouring units together while the piece stays within n tokens."""
    out, cur = [], None
    for a, b in units:
        if cur and p.tokens(cur[0], b) <= n: cur[1] = b
        else:
            if cur: out.append(tuple(cur))
            cur = [a, b]
    return out + ([tuple(cur)] if cur else [])
def short(p, a, b, n):
    """The sentences between a and b; one longer than n (a formula, a broken table) is cut every n tokens."""
    out = []
    for x, y in p.sentences(a, b):
        i, j = bisect.bisect_left(p.a, x), bisect.bisect_left(p.a, y); out += [(x, y)] if j - i <= n else [(p.a[k], p.b[min(k + n, j) - 1]) for k in range(i, j, n)]
    return out
def sentences(p, n): return pack(p, [s for a, b, _ in p.paragraphs for s in short(p, a, b, n)], n)
def own(p, n):
    """The document's own breaks: paragraphs together while they fit, never across a heading; a paragraph longer than n is cut between sentences."""
    out, i = [], 0; P = p.paragraphs
    while i < len(P):
        j = i
        while j < len(P) and P[j][2] == P[i][2]: j += 1
        units = []
        for a, b, _ in P[i:j]: units += [(a, b)] if p.tokens(a, b) <= n else pack(p, short(p, a, b, n), n)
        out += pack(p, units, n); i = j
    return out
def sections(p):
    out = []
    for a, b, s in p.paragraphs:
        if out and out[-1][2] == s: out[-1] = (out[-1][0], b, s)
        else: out.append((a, b, s))
    return [(a, b) for a, b, _ in out]
CUTS = {f'windows-{n}': (lambda p, n=n: windows(p, n)) for n in (50, 100, 136, 200, 400)}   # 136: the mean size of own-200, a control added after the review
CUTS |= {f'windows-{n}-over{o}': (lambda p, n=n, o=o: windows(p, n, o)) for n, o in ((200, 50), (200, 100))}
CUTS |= {f'sentences-{n}': (lambda p, n=n: sentences(p, n)) for n in (50, 100, 200, 400)}
CUTS |= {f'own-{n}': (lambda p, n=n: own(p, n)) for n in (50, 100, 200, 400)}
CUTS |= {'sentence': lambda p: [s for a, b, _ in p.paragraphs for s in p.sentences(a, b)], 'paragraph': lambda p: [(a, b) for a, b, _ in p.paragraphs], 'section': sections}

# ---------------------------------------------------------------- the questions
@lru_cache(None)
def load():
    """papers {id: Paper}; questions [{id, paper, question, answers, sheets}]: a sheet is one annotator's marked sentences, [(start, end)], all of them in the text (no table, no figure).
    Also the two halves of the papers: 'choose' and 'report'."""
    import pandas as pd
    P = {x['id']: Paper(x) for x in W.qasper()[0]}; Q = []; count = dict(questions=0, no_answer=0, answers=0, one=0, several=0, table=0, none=0)
    for _, r in pd.read_parquet(W.path('raw', 'qasper', 'validation.parquet')).iterrows():
        p = P[r['id']]; q = r['qas']
        for qid, question, ans in zip(q['question_id'], q['question'], q['answers']):
            count['questions'] += 1; A = [x for x in ans['answer'] if not x['unanswerable']]; sheets, paras, answers = [], [], []
            if not A: count['no_answer'] += 1; continue
            for x in A:
                count['answers'] += 1; answers.append(x['free_form_answer'] or ', '.join(x['extractive_spans']) or ('Yes' if x['yes_no'] else 'No'))
                ev = [e.strip() for e in x['evidence'] if e.strip()]; table = any(e.startswith('FLOAT') for e in ev)
                count['none' if not ev else 'table' if table else 'one' if len(ev) == 1 else 'several'] += 1
                if table or not ev: continue
                at = [p.text.find(e) for e in ev]; sheet = []
                for h in {h.strip() for h in x['highlighted_evidence'] if h.strip()}:
                    k = next((p.text.find(h, a, a + len(e)) for a, e in zip(at, ev) if a >= 0 and p.text.find(h, a, a + len(e)) >= 0), -1); sheet.append((k, k + len(h)))
                if sheet and min(sheet)[0] >= 0 and min(at) >= 0:
                    sheet = sorted(sheet)
                    if sheet not in sheets: sheets.append(sheet); paras.append([(a, a + len(e)) for a, e in zip(at, ev)])
            if sheets: Q.append(dict(id=qid, paper=r['id'], question=question.strip(), answers=answers, sheets=sheets, paragraphs=paras))
    ids = sorted(P); random.Random(11).shuffle(ids); half = {'choose': set(ids[:140]), 'report': set(ids[140:])}
    return P, Q, half, count

# ---------------------------------------------------------------- the score
def whole(chunks, q, key='sheets'):
    """Every marked sentence of one annotator stands complete in some chunk."""
    return any(all(any(a <= x and y <= b for a, b in chunks) for x, y in sheet) for sheet in q[key])
def read(p, ranked, allowance, once=False):
    """The pieces wren gets when it reads down the ranking until the allowance (in tokens) is used up; the last piece is cut. once: text that was already handed over is not paid for again."""
    out, used = [], 0; seen = np.zeros(p.n, bool) if once else None
    for a, b in ranked:
        i, j = bisect.bisect_left(p.a, a), bisect.bisect_left(p.a, b)
        if once:
            new = [t for t in range(i, j) if not seen[t]]; left = allowance - used
            if len(new) > left: j = new[left] if left else i; new = new[:left]
            seen[i:j] = True; n = len(new)
        else:
            j = min(j, i + allowance - used); n = j - i
        if j > i: out.append((p.a[i], p.b[j - 1]))
        used += n
        if used >= allowance: break
    return out, used
def join(spans):
    out = []
    for a, b in sorted(spans):
        if out and a <= out[-1][1] + 1: out[-1][1] = max(out[-1][1], b)
        else: out.append([a, b])
    return out
def found(spans, q, key='sheets'):
    """Every marked sentence of one annotator was handed over complete."""
    return whole(join(spans), q, key)
def paired(papers, a, b, n=10000):
    """Mean of b - a in points of 100 questions, with the 95% range when whole papers are drawn (questions about one paper are linked)."""
    ids = sorted(set(papers)); k = {x: i for i, x in enumerate(ids)}; s = np.zeros(len(ids)); c = np.zeros(len(ids))
    for x, u, v in zip(papers, a, b): s[k[x]] += v - u; c[k[x]] += 1
    i = np.random.default_rng(0).integers(0, len(ids), (n, len(ids))); d = s[i].sum(1) / c[i].sum(1); lo, hi = np.percentile(d, [2.5, 97.5])
    return [round(100 * float(x), 1) for x in (s.sum() / c.sum(), lo, hi)]
def write(name, v):
    os.makedirs(HERE + '/out', exist_ok=True); json.dump(v, open(f'{HERE}/out/{name}.json', 'w'), indent=1, ensure_ascii=False); print('wrote out/' + name)
