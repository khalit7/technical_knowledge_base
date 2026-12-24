"""Section 5, step by step: how well "infant" fits at every place of one sentence, before anything is cut or pressed together.
  HF_HUB_OFFLINE=1 OMP_NUM_THREADS=4 nice -n 15 ~/kb_data/rag/venv/bin/python -B fit.py      writes fit.json"""
import json, math, torch, enc
from transformers import AutoModelForMaskedLM, AutoTokenizer
_, repo, rev = enc.MODELS['splade-doc']; p = enc.W.snapshot(repo, rev); t = AutoTokenizer.from_pretrained(p); m = AutoModelForMaskedLM.from_pretrained(p).eval(); x = t(['The drug was given to newborns.'], return_tensors='pt')
with torch.no_grad(): c = m(**x).logits[0][:, t.convert_tokens_to_ids('infant')].tolist()
out = {'sentence': 'The drug was given to newborns.', 'word': 'infant', 'fit at each place': [[w, round(v, 3)] for w, v in zip(t.convert_ids_to_tokens(x['input_ids'][0].tolist()), c)], 'largest': round(max(c), 3), 'weight': round(math.log(1 + max(0, max(c))), 3)}
json.dump(out, open(f'{enc.H}/fit.json', 'w'), indent=1); print(out)
