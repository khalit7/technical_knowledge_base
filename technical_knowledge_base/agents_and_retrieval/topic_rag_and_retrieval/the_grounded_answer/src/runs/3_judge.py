"""Question 7: citation recall and precision (ALCE) of the answers that cite after each sentence, with Qwen2.5-14B-Instruct as judge.
  python 3_judge.py cases    CPU: splits the answers, writes ~/kb_data/rag/l13/judge_cases.json and 3_hand_cases.md, 48 cases to read by hand, without any answer of the judge
  python 3_judge.py judge    GPU, under gpu1: the judge's P(yes) for every case; ~/kb_data/rag/l13/judge.json
  python 3_judge.py count    CPU: the judge against the marks made by hand (3_hand.json), then the scores; 3_judge.json"""
import json, os, random, re, sys
import numpy as np
import common as C, ragw as W
JUDGE = ('Qwen/Qwen2.5-14B-Instruct', 'cf98f3b3bbb457ad9e2bb7baf9a0125b6b88caa8'); s = C.s; CA = f'{C.BIG}/judge_cases.json'
MARK = r'(?:\[\d+(?:\s*,\s*\d+)*\]\s*)+'; nums = lambda x: [int(i) for b in re.findall(r'\[([\d,\s]+)\]', x) for i in re.findall(r'\d+', b)]
def split(a):
    """[(sentence without its numbers, [numbers])] of the text before the verdict line. wren mostly writes the number in front of a line, sometimes behind the sentence, sometimes both.
    Numbers in front of a line count for every sentence of the line that has none of its own; numbers behind a sentence count for it; "[3] discusses ..." belongs to what follows."""
    out = []
    for line in re.split(r'(?:^|\n)\W*verdict\b', a, flags=re.I)[0].split('\n'):
        front, here, ended = [], [], True                                           # here: [text, numbers] of this line; ended: the last text ends a sentence
        for part in re.split('(' + MARK + ')', line.strip()):
            if not part.strip(): continue
            if re.fullmatch(MARK, part):
                pending = nums(part)
                if not here: front = pending
                else: here[-1][1] += pending
                last = part; continue
            text = part.strip()
            if here and ended and text[0].islower(): here[-1][1] = here[-1][1][:-len(pending)]; here.append([text, list(pending)]); text = ''   # "... say. [3] discusses": the number belongs to what follows
            elif here and not ended: here[-1][0] += ' ' + text if text[0] not in '.,;:!?)' else text; text = here.pop(); n = text[1]; text = text[0]
            else: n = []
            if text:
                s_ = [x for x in re.split(r'(?<=[.!?])\s+(?=[A-Z"\u201c(])', text) if x.strip()]
                if s_ and len(s_[0]) < 2 and here: s_ = s_[1:]
                here += [[x, (n if k == 0 else [])] for k, x in enumerate(s_)]
            ended = bool(here) and here[-1][0].rstrip()[-1:] in '.!?'
        out += [(x.strip(), sorted(set(n or front))) for x, n in here if len(x.split()) > 2]
    return out
def cases():
    A = json.load(open(f'{C.BIG}/cites.json')); out = {}; ans = {}
    for q, v in A.items():
        vd = C.read(v['answer'])['verdict']; ans[q] = {'verdict': vd, 'ids': v['ids'], 'sentences': []}
        if vd not in ('SUPPORT', 'CONTRADICT'): continue
        for t, n in split(v['answer']):
            good = [i for i in n if 1 <= i <= len(v['ids'])]; ans[q]['sentences'].append({'text': t, 'cites': n}); subs = {tuple(good)} | {(i,) for i in good} | {tuple(j for j in good if j != i) for i in good}
            for c in subs:
                if c: out[f'{q}|{len(ans[q]["sentences"]) - 1}|{",".join(map(str, c))}'] = {'sentence': t, 'passages': [v['ids'][i - 1] for i in c]}
    return ans, out
text = lambda ids: '\n\n'.join(f'{t}\n{x.strip()}' for t, x in C.passages(ids))
PROMPT = 'Text:\n{t}\n\nSentence:\n{c}\n\nDoes the text show that the sentence is true? Judge by the text alone. A sentence that says more than the text, or something else, is not shown. Answer with one word, Yes or No.'
if sys.argv[1] == 'cases':
    ans, ca = cases(); json.dump({'answers': ans, 'cases': ca}, open(CA, 'w'), ensure_ascii=False); full = [k for k in ca if k.count('|') == 2 and [int(x) for x in k.split('|')[2].split(',')] == [i for i in ans[k.split('|')[0]]['sentences'][int(k.split('|')[1])]['cites'] if i <= 3]]
    r = random.Random(13); pick = r.sample(full, 48); print(len(ans), 'answers,', len(ca), 'cases, whole sets', len(full))
    with open(f'{C.BIG}/hand_cases.md', 'w') as f:
        for i, k in enumerate(pick, 1): f.write(f'\n######## {i} {k}\nSENTENCE: {ca[k]["sentence"]}\nTEXT: {text(ca[k]["passages"])}\n')
    json.dump(pick, open(f'{C.H}/3_hand_picked.json', 'w'))
if sys.argv[1] == 'judge':
    import torch
    from transformers import AutoModelForCausalLM, AutoTokenizer
    torch.set_num_threads(4); p = W.snapshot(*JUDGE); tok = AutoTokenizer.from_pretrained(p); m = AutoModelForCausalLM.from_pretrained(p, dtype=torch.bfloat16, device_map={'': 0}).eval(); ca = json.load(open(CA))['cases']; out = {}
    yes, no = ([tok.encode(x, add_special_tokens=False)[0] for x in w] for w in (('Yes', 'yes'), ('No', 'no')))
    for i, (k, c) in enumerate(ca.items()):
        x = tok(tok.apply_chat_template([{'role': 'user', 'content': PROMPT.format(t=text(c['passages']), c=c['sentence'])}], add_generation_prompt=True, tokenize=False), return_tensors='pt').to('cuda')
        with torch.no_grad(): l = m(**x, logits_to_keep=1).logits[0, -1].float().softmax(-1)
        y, n = float(l[yes].sum()), float(l[no].sum()); out[k] = {'yes': round(y / (y + n), 4), 'mass': round(y + n, 4)}
        if i % 100 == 0: print(i, len(ca), flush=True); json.dump(out, open(f'{C.BIG}/judge.json', 'w'))
    json.dump(out, open(f'{C.BIG}/judge.json', 'w')); print('done', len(out))
if sys.argv[1] == 'count':
    d = json.load(open(CA)); ans, ca = d['answers'], d['cases']; J = json.load(open(f'{C.BIG}/judge.json')); hand = json.load(open(f'{C.H}/3_hand.json'))['marks']; assert set(J) == set(ca) and len(hand) == 48
    ok = lambda q, i, c: J[f'{q}|{i}|{",".join(map(str, c))}']['yes'] > .5; h = {'both yes': 0, 'both no': 0, 'judge yes, hand no': 0, 'judge no, hand yes': 0}; off = []
    for k, y in hand.items():
        j = J[k]['yes'] > .5; key = ('both yes' if y else 'both no') if j == y else 'judge yes, hand no' if j else 'judge no, hand yes'; h[key] += 1
        if j != y: off.append(k)
    rows = {}
    for q, a in ans.items():
        if a['verdict'] not in ('SUPPORT', 'CONTRADICT') or not a['sentences']: continue
        rec, pre = [], []
        for i, x in enumerate(a['sentences']):
            c = [n for n in x['cites'] if 1 <= n <= len(a['ids'])]; r = bool(c) and ok(q, i, c); rec.append(r); x['recall'] = r
            for n in x['cites']:
                rest = [m for m in c if m != n]; pre.append(bool(r and n in c and not (not ok(q, i, [n]) and rest and ok(q, i, rest))))
        rows[q] = {'recall': np.mean(rec), 'precision': np.mean(pre) if pre else 0.0, 'n': len(rec), 'cites': len(pre), 'bad pointers': sum(n < 1 or n > len(a['ids']) for x in a['sentences'] for n in x['cites']), 'uncited': sum(not x['cites'] for x in a['sentences']), 'right': a['verdict'] == s.label(q)}
    v = list(rows.values()); f = lambda g: {'answers': len(g), 'citation recall': round(float(np.mean([x['recall'] for x in g])), 3), 'citation precision': round(float(np.mean([x['precision'] for x in g])), 3), 'every sentence supported': int(sum(x['recall'] == 1 for x in g))}
    res = {'judge': JUDGE, 'judge against the hand, 48 cases': h, 'where they differ': off, 'all': f(v), 'verdict right': f([x for x in v if x['right']]), 'verdict wrong': f([x for x in v if not x['right']]), 'sentences': sum(x['n'] for x in v), 'numbers': sum(x['cites'] for x in v), 'numbers that point to no passage': sum(x['bad pointers'] for x in v), 'sentences without a number': sum(x['uncited'] for x in v), 'by answer': {q: {k: (round(float(y), 3) if isinstance(y, float) else bool(y) if k == 'right' else int(y)) for k, y in x.items()} for q, x in rows.items()}}
    json.dump(res, open(f'{C.H}/3_judge.json', 'w'), indent=1, default=float); print(json.dumps({k: x for k, x in res.items() if k != 'by answer'}, indent=1, default=float))
