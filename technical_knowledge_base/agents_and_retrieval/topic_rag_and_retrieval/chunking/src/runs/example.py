"""The one paper and the one question of the page, whole: writes out/example.json. Parts that need context.py's lines or late.py's model are filled when those exist."""
from chunks import *
ID, ASKED = '1908.05828', 'What is the source of their dataset?'
P, Q, half, _ = load(); p = P[ID]; q = next(x for x in Q if x['paper'] == ID and x['question'] == ASKED); S = q['sheets'][1][0]; r3 = lambda x: round(float(x), 3); tk = lambda c: bisect.bisect_left(p.a, c)
head = lambda a: p.section(a).replace(' ::: ', ', ') + '. '; lines = json.load(open(BIG + '/lines.json'))[ID] if os.path.exists(BIG + '/lines.json') else None
o = dict(title=p.title, tokens=p.n, question=ASKED, answers=q['answers'], sheets=[[p.text[a:b] for a, b in s] for s in q['sheets']], sentence_at=[tk(S[0]), tk(S[1])], half=[h for h in half if ID in half[h]][0],
    paragraphs=[dict(start=tk(a), end=tk(b), section=s) for a, b, s in p.paragraphs], sections=len(sections(p)), section_text=[p.text[a:b] for a, b, s in p.paragraphs if 'OurNepali' in s])
o['cuts of the section'] = {n: [[tk(a), tk(b), p.text[a:b]] for a, b in CUTS[n](p) if tk(b) > 2310 and tk(a) < 2700] for n in ('windows-200', 'sentences-200', 'own-200')}
o['whole'] = {n: [bool(whole(CUTS[n](p), dict(sheets=[s]))) for s in q['sheets']] for n in ('windows-50', 'windows-100', 'windows-200', 'windows-400', 'sentences-200', 'own-200')}
o['boundary'] = p.text[p.a[2392]:p.b[2399]] + ' | ' + p.text[p.a[2400]:p.b[2407]]
for m in ('bge', 'minilm'):
    e = W.encoder(m); v = W.encode(e, [ASKED], W.prefix(m))[0]; lib = list(P); X = W.encode(e, [P[i].text for i in lib]); s = X @ v; d = {'the whole paper': dict(cosine=r3(s[lib.index(ID)]), place=int((s > s[lib.index(ID)]).sum()) + 1, of=len(lib), reads=W.EMBEDDERS[m]['max_len'] - 2)}
    for n in ('windows-50', 'windows-100', 'windows-200', 'windows-400', 'own-100', 'own-200', 'own-400', 'sentence'):
        for how in ('', '+heading') + (('+line',) if lines and n in ('own-200', 'sentence') else ()):
            C = CUTS[n](p); T = [(head(a) if how == '+heading' else lines[f'{a}-{b}'] + ' ' if how else '') + p.text[a:b] for a, b in C]; s = W.encode(e, T) @ v; r = np.argsort(-s, kind='stable'); at = next((k for k, j in enumerate(r, 1) if C[j][0] <= S[0] and S[1] <= C[j][1]), None)
            sp = [C[j] for j in r]; d[n + how] = dict(pieces=len(C), place=at, cosine=r3(s[r[at - 1]]) if at else None, first=r3(s[r[0]]), read_until=sum(p.tokens(*c) for c in sp[:at]) if at else None, found={t: bool(found(read(p, sp, t)[0], q)) for t in (250, 500, 1000, 2000)}, found5=bool(found(sp[:5], q)), tokens5=sum(p.tokens(*c) for c in sp[:5]),
                order=[[tk(C[j][0]), tk(C[j][1])] for j in r] if n in ('windows-200', 'own-200') and not how else None, top=[[tk(C[j][0]), tk(C[j][1]), r3(s[j]), p.section(C[j][0]), p.text[C[j][0]:C[j][1]][:260]] for j in r[:6]], piece=T[int(r[at - 1])][:900] if at else None)
    o[m] = d
try:
    import late
    t, m, dev = late.load_model(); C = CUTS['sentence'](p); v = late.alone(t, m, dev, ['search_query: ' + ASKED])[0]; o['late'] = {}
    for how, X in (('alone', late.alone(t, m, dev, ['search_document: ' + p.text[a:b] for a, b in C])), ('late', late.late(t, m, dev, p, C))):
        s = X @ v; r = np.argsort(-s, kind='stable'); j = C.index(tuple(S)); o['late'][how] = dict(cosine=r3(s[j]), place=int((s > s[j]).sum()) + 1, first=r3(s.max()), of=len(C), top=[[r3(s[k]), p.text[C[k][0]:C[k][1]][:160]] for k in r[:5]])
        Y = X @ X[j]; o['late'][how]['closest'] = [[r3(Y[k]), p.text[C[k][0]:C[k][1]][:160]] for k in np.argsort(-Y)[1:4]]
except SystemExit as x: print('late.py waits:', x)
if lines: a, b = S; o['line for the sentence'] = lines[f'{a}-{b}']; c = next(c for c in CUTS['own-200'](p) if c[0] <= a and b <= c[1]); o['line for its piece'] = lines[f'{c[0]}-{c[1]}']
write('example', o)
# the two papers of the workbench
def give(i):
    p = P[i]; g = [p.a[0]] + [y - x for x, y in zip(p.a, p.a[1:])]; return dict(id=i, title=p.title, text=p.text, gaps=g, lens=[y - x for x, y in zip(p.a, p.b)], paragraphs=[list(x) for x in p.paragraphs], questions=[dict(question=x['question'], sheets=x['sheets']) for x in sorted((x for x in Q if x['paper'] == i), key=lambda x: x['question'] != ASKED)])
json.dump([give(i) for i in (ID, '2002.01320')], open(HERE + '/papers.json', 'w'), separators=(',', ':'), ensure_ascii=False)
