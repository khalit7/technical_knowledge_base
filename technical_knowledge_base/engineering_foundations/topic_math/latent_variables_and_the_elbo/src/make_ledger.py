"""Draft src/ledger.json from the variational page's units (ids kept) that belong to latent variables, the ELBO, mean field and VAEs.
Its flows, diffusion, score, guidance and flow-matching units stay there (lesson 21); its section 5 went to lesson 19. rekey.json holds new keys. The units are read from commit 98993d10d, the last one before lesson 21 rebuilt that page. usage (repo root): python3 -B <page>/src/make_ledger.py"""
import json, os, re, subprocess, sys
sys.path.insert(0, 'html_utils'); sys.dont_write_bytecode = True
import ledger as L
M = 'engineering_foundations/topic_math/'; KB = 'technical_knowledge_base/'; ME = M + 'latent_variables_and_the_elbo'; here = L.norm(L.visible(ME))
REKEY = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'rekey.json'))); SKIP = set(REKEY.pop('skip', [])); out, miss = [], []
want = lambda i: (5 <= i <= 175 or 210 <= i <= 290 or 504 <= i <= 530 or 531 <= i <= 539 or 547 <= i <= 556 or 585 <= i <= 593) and i != 12 and i not in SKIP
for u in json.loads(subprocess.check_output(['git', 'show', '98993d10d:' + KB + M + 'variational_inference_and_generative_models/src/ledger.json'])):
    if not want(u['id']): continue
    v = dict(u); v['source'] = M + 'variational_inference_and_generative_models'; v.pop('note', None)
    if v['label'] == 'core': v['label'] = 'depth'      # they stand in the Advanced tab here
    if v['key'] and L.norm(v['key']) not in here:         # this page writes ln where that one wrote log
        k = L.norm(re.sub(r'log(?=[\s\u2061])', 'ln', re.sub(r'\\log', r'\\ln', v['key']))); v['key'] = k if k in here else v['key']
    v.update(REKEY.get(str(v['id']), {}))
    away = v['label'].startswith('owned') or v.get('where')
    (out if v['label'] == 'fat' or away or (v['key'] and L.norm(v['key']) in here) else miss).append(v)
json.dump(sorted(out + miss, key=lambda u: u['id']), open(KB + ME + '/src/ledger.json', 'w'), indent=1, ensure_ascii=False)
print(len(out), 'found', len(miss), 'missing')
for u in miss: print(u['id'], u['label'], '|', u['key'][:90], '|', u['text'][:230])
