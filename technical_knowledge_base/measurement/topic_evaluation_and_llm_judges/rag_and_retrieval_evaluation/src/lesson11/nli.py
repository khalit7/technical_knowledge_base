"""Lesson 11: the NLI checker, cross-encoder/nli-deberta-v3-base (Apache 2.0, trained on SNLI and MultiNLI), on the RAGTruth
items of judge_items.jsonl. The answer is split into sentences (a regex on . ! ? followed by a space); each sentence is the
hypothesis and each passage on its own the premise (truncated to 512 tokens); a sentence counts as supported when some
passage gives "entailment" the highest of the three probabilities. An answer is flagged when any sentence is not supported.
CPU, 4 threads. Writes out/nli.json: {item id: [[sentence, best entailment probability, supported], ...]}.
Usage: nice -n 15 ~/kb_data/inference/venv/bin/python nli.py"""
import json, os, re, glob, torch
from transformers import AutoTokenizer, AutoModelForSequenceClassification
torch.set_num_threads(4)
HERE = os.path.dirname(os.path.abspath(__file__))
L11 = os.path.expanduser(os.environ.get('L11', '~/kb_data/evaluation/l11'))
P = glob.glob(f'{L11}/hf/models--cross-encoder--nli-deberta-v3-base/snapshots/*/')[0]
tok = AutoTokenizer.from_pretrained(P); m = AutoModelForSequenceClassification.from_pretrained(P).eval()
lab = {v.lower(): int(k) for k, v in m.config.id2label.items()}
def sents(t):
    return [s.strip() for s in re.split(r'(?<=[.!?])\s+', t.strip()) if len(s.strip()) > 2]
out = {}
items = [json.loads(l) for l in open(f'{L11}/judge_items.jsonl')]
for it in items:
    if it['kind'] not in ('rt', 'rt_long'): continue
    rows = []
    for s in sents(it['answer']):
        x = tok(it['passages'], [s] * len(it['passages']), truncation='only_first', max_length=512, padding=True, return_tensors='pt')
        with torch.no_grad(): p = torch.softmax(m(**x).logits, -1)
        best = int(p[:, lab['entailment']].argmax()); pe = float(p[best, lab['entailment']])
        sup = bool((p.argmax(-1) == lab['entailment']).any())
        rows.append([s, round(pe, 4), sup])
    out[it['id']] = rows
json.dump(out, open(f'{HERE}/out/nli.json', 'w'), indent=0)
print(len(out), 'items')
