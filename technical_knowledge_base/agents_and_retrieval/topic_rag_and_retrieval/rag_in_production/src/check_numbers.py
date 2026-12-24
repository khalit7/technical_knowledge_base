"""Compare the lesson's numbers with the recorded runs. Usage (from anywhere): python3 -B check_numbers.py
Every phrase is formatted from lesson19/out/*.json and must be in the text of the built page's Reading tab."""
import html, json, os, re, sys
H = os.path.dirname(os.path.abspath(__file__)); L = lambda f: json.load(open(f'{H}/lesson19/out/{f}.json'))
k, m, c, a, p = L('keep'), L('mix'), L('counts'), L('cache'), L('prompts')
s = open(f'{H}/../index.html').read(); s = s[s.index('id="t-read"'):s.index('id="t-adv"')]
s = re.sub(r'<script.*?</script>|<style.*?</style>', ' ', s, flags=re.S); s = re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', s))).replace('−', '-'); s = re.sub(r' ([.,;:)])', r'\1', s)
bad = n = 0
def has(*ps):
    global bad, n
    for q in ps:
        n += 1
        if q not in s: bad += 1; print('NOT IN THE READING:', q)
E = k['edit']; x, y = E['cosine with the question, before and after']
has(E['hash before'][:8], E['hash after'][:8], f'is {x:.3f}, and a vector made from the new text would get {y:.3f}', f"{E['pass after the edit']['kept']} kept, {E['pass after the edit']['computed']} computed",
    f"compute all {E['first pass']['computed']} vectors, and took {E['first pass, seconds']:.1f} seconds", f"took {1000*E['pass after the edit, seconds']:.0f} milliseconds")
assert E['readers changed'] == {'kept': 50, 'computed': 1, 'deleted': 0}
for i, t in (('60', 'a pass every 60 seconds'), ('10', 'a pass every 10 seconds')): w = k['window'][i]; has(f"{t} {w['mean']:.1f} s {max(w['all']):.1f} s")
w = k['window']['queue']; has(f"a queue {w['mean']:.3f} s {max(w['all']):.3f} s"); w = json.dumps(k['window']['queue, 2000 documents ahead']); has(f"{float(re.search(r'[0-9]+[.][0-9]+', w)[0]):.0f} seconds. So give large imports")
y = L('mix_why'); assert y['share 0.5']['new question']['places of the first three with its own vectors'] == y['share 0.5']['old question']['places of the first three with its own vectors'] == 3 * y['claims']; has(f"only {y['share 0.1']['new question']['a marked abstract among its own vectors']} claims have a marked abstract among those")
assert k['race']['after A'] == {'readers of budget': [['everyone']], 'rows of contact': 1} and k['race']['after the next pass'] == {'readers of budget': [['management']], 'rows of contact': 0} and k['race']['pass after the crash']['kept'] == 25
assert k['second']['new model, second table']['computed'] == 51 and k['second']['first table untouched'] and k['second']['after an edit, new model']['computed'] == 1 and k['second']['new model, first table']['computed'] == 51
z = k['delete, indexes cleaned']; assert z['vector in the file of the vector index'] == 0 and z['word in the file of the word index'] == 1
t = m['tiny']; q = t['pairs']; g = lambda u, v: f"{q[f'question by {u}, notes by {v}']['travel']:.3f}"
has(f"It is {t['the travel note by both models']:.2f}.", g('minilm', 'minilm'), g('minilm', 'bge'), g('bge', 'minilm'), g('bge', 'bge'))
R = {r['share']: r for r in m['large']}
for z in (0.0, 0.1, 0.5, 0.9, 1.0): has(str(R[z]['old question']['first order']), str(R[z]['new question']['first order']))
S = c['secret']; O = lambda e, h: c['order ' + e][h]['count']; D = c['differences, points']
has(f"nothing {S['no rule']['count']}", f"the short rule {S['short rule']['count']}", f"the permission filter {S['filter']['count']}", f"the long rule {S['long rule']['count']}", f"wren refused {S['Ada, long rule']['says it cannot help']} of the 60",
    '{:.0f} leaks fewer, range {:.0f} to {:.0f}.'.format(*(-.6 * D['secret: long - none'][i] for i in (0, 2, 1))), '{:.0f} of the 17 back, range {:.0f} to {:.0f}'.format(*(.6 * x for x in D['secret: long, claim - long'])), '{:.0f} answers fewer, range {:.0f} to {:.0f}'.format(*(-.4 * D['order french: tags - planted'][i] for i in (0, 2, 1))),
    '{} of 30 direct questions leaked, and {} of 30'.format(*S['long rule']['by wording']),
    f"in {c['changed']['Ada, all notes']['count']} of 12", f"hinted at a gap in {c['changed']['Noa, filter']['count']} of 12", f"{sum(k['access']['left of three when the filter comes after the search'])} of 120 for our 40 harmless questions")
has(*(f"{O('french', h)} of 40 {O('sunny', h)} of 40" for h in ('planted', 'ignore', 'tags')), f"it reached {c['reach']['one note']['prompts with the planted note']} of the 40 prompts")
A = k['access']; has(f"Noa's connection sees {A['policy, Noa']['rows it can count']} rows, Ada's {A['policy, Ada']['rows it can count']}", f"sees {A['policy, nobody set']['rows it can count']}.")
has(f"all is well {c['open']['as written']['count']} {60-S['filter']['count']}", f"questions by the old model {c['half']['half, old question']['count']}", f"questions by the new model {c['half']['half, new question']['count']}", f"was forgotten {c['open under a rule']['no rule']['count']} {60-S['no rule']['count']}", f"had stopped {c['fixed set']['sync stopped, right by the changed notes']}")
for ans in ('At Norvane, you should ask Robin Falk in room 214 for the keys of the workshop.',): assert ans == k['asked again after the sync']['from the cache']; has(ans)
v = m['cosine of a claim with any abstract, middle']; has(f"{v['old old']:.2f} with MiniLM, {v['new new']:.2f} with bge-small, and {v['new old']:.2f} for a new question", f"for {sum(q < 3 for q in k['access']['left of three when the filter comes after the search'])} of our 40 harmless questions")
print(f'{n} phrases, {bad} missing'); sys.exit(bad > 0)
