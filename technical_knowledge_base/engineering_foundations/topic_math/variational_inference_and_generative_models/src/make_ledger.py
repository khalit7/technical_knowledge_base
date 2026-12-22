"""Relabel src/ledger.json after the rebuild as lesson 21 (unit ids kept). Units about the ELBO and the VAE are owned by lesson 20, units about gradients through a draw by lesson 19,
with the keys that those pages' own ledgers use; the others keep their key, with log written ln. rekey.json holds what a person decided. usage (repo root): python3 -B <page>/src/make_ledger.py <ledger before the rebuild>"""
import json, os, re, sys
sys.path.insert(0, 'html_utils'); sys.dont_write_bytecode = True
import ledger as L
M = 'engineering_foundations/topic_math/'; ME, L20, L19 = M + 'variational_inference_and_generative_models', M + 'latent_variables_and_the_elbo', M + 'sampling_and_gradients_through_randomness'
KB = 'technical_knowledge_base/'; page = {p: L.norm(L.visible(p)) for p in (ME, L20, L19)}; here = os.path.dirname(os.path.abspath(__file__))
led = lambda p: json.load(open(f'{KB}{p}/src/ledger.json')); k20 = {u['id']: u for u in led(L20) if u.get('source') == ME}
rk = os.path.join(here, 'rekey.json'); REKEY = json.load(open(rk)) if os.path.exists(rk) else {}
t = lambda s: L.norm(re.sub(r'[^a-z0-9]+', ' ', L.norm(s))); k19 = {t(u['text'])[:90]: u for u in led(L19)}
ln = lambda k: L.norm(re.sub(r'log(?=[\s\u2061])', 'ln', re.sub(r'\\log', r'\\ln', k))); out, miss = [], []
for u in json.load(open(sys.argv[1])):
    v = dict(u); r = REKEY.get(str(u['id']))
    if r: v.update(r)
    elif u['label'] == 'fat' or u['label'].startswith('owned'): pass
    else:
        k = next((k for k in (L.norm(u['key']), ln(u['key'])) if k and k in page[ME]), None); o, n = k20.get(u['id']), k19.get(t(u['text'])[:90])
        if k: v.update(label='depth', key=k)
        elif o and o['label'] != 'fat' and not o['label'].startswith('owned') and L.norm(o['key']) in page[L20]: v.update(label='owned:' + L20, key=o['key'], where='')
        elif n and n['label'] != 'fat' and L.norm(n['key']) in page[L19]: v.update(label='owned:' + L19, key=n['key'], where='')
        elif o and o['label'] == 'fat': v.update(label='fat')
        else: miss.append(v)
    out.append(v)
json.dump(out, open(os.path.join(here, 'ledger.json'), 'w'), indent=1, ensure_ascii=False); print(len(out), 'units,', len(miss), 'missing')
for u in miss: print(u['id'], u['label'], '|', u['key'][:80], '|', u['text'][:260])
