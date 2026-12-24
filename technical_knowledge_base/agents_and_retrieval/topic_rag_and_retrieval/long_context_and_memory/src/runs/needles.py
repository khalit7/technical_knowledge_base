"""Part A's jobs: 200 made-up sentences in SciFact's abstracts. Writes jobs/A_length, A_place, A_alike and claude_needles.json."""
import common as C, random, re, json
s = C.s
PLACES = '''the Eiffel Tower|Paris;the Colosseum|Rome;the Brandenburg Gate|Berlin;the Sagrada Familia|Barcelona;the Acropolis|Athens;Buckingham Palace|London;the Golden Gate Bridge|San Francisco;the Empire State Building|New York;the Kremlin|Moscow;the Hermitage Museum|Saint Petersburg;the Hagia Sophia|Istanbul;the Taj Mahal|Agra;the Burj Khalifa|Dubai;the Petronas Towers|Kuala Lumpur;the Forbidden City|Beijing;the Oriental Pearl Tower|Shanghai;the Sensoji temple|Tokyo;the Kinkaku-ji temple|Kyoto;the Marina Bay Sands hotel|Singapore;the Christ the Redeemer statue|Rio de Janeiro;the CN Tower|Toronto;the Space Needle|Seattle;the Willis Tower|Chicago;the Lincoln Memorial|Washington;the Hollywood Sign|Los Angeles;the Fenway Park stadium|Boston;the Liberty Bell|Philadelphia;the Alamo|San Antonio;the Gateway Arch|St. Louis;the Rialto Bridge|Venice;the Uffizi Gallery|Florence;the Leaning Tower|Pisa;the Charles Bridge|Prague;the Schönbrunn Palace|Vienna;the Rijksmuseum|Amsterdam;the Atomium|Brussels;the Little Mermaid statue|Copenhagen;the Vasa Museum|Stockholm;the Belém Tower|Lisbon;the Prado Museum|Madrid;the Alhambra|Granada;Edinburgh's rival, the Kelvingrove Museum|Glasgow;the Semperoper|Dresden;the Neues Rathaus on Marienplatz|Munich;the Fisherman's Bastion|Budapest;the Wawel Castle|Krakow;the Blue Mosque of Sheikh Lotfollah|Isfahan;the Great Sphinx|Giza;the Opera House with the white sails|Sydney;the Obelisco on Avenida 9 de Julio|Buenos Aires'''.replace("Edinburgh's rival, the", 'the').replace('Blue Mosque of Sheikh Lotfollah', 'Sheikh Lotfollah Mosque').split(';')
PLACES = [p.split('|') for p in PLACES]; assert len(PLACES) == 50
FIRST = 'Ines Marek Leonie Tobias Astrid Rufus Nadia Hugo Selma Oskar Wanda Felix Imani Jonas Mirela Casper Odile Bruno Thea Milan'.split()
LAST = '''Halvorsen Brandl Okafor Tremblay Vukovic Lindqvist Pereira Castellan Dvorak Ferreira Galanis Hartwig Ibsen Jankowski Kowalczyk Laurent Mbeki Nakagawa Oyelaran Petrescu Quintero Rosenthal Sandoval Takahashi Ulrich Valdez Whitcombe Xanthos Yamamoto Zielinski Abernathy Bjornson Cardoso Delacroix Eriksen Fontaine Grimaldi Hollander Iversen Jovanovic Kaminski Lombardi Marchetti Novotny Olufsen Paszek Radcliffe Santoro Thibault Underhill'''.split(); assert len(LAST) == 50
r = random.Random(16)
names = [f'{f} {l}' for l in LAST for f in r.sample(FIRST, 4)]; r.shuffle(names)          # 200 different names, each surname four times
N = [{'id': i, 'name': names[i], 'mark': PLACES[i % 50][0], 'city': PLACES[i % 50][1], 'hay': (i // 50 * 7 + i) % 10, 'depth': (.1, .3, .5, .7, .9)[(i % 50 + i // 50) % 5]} for i in range(200)]
for n in N: n['text'] = f"{n['name']}'s flat is next to {n['mark']}."; n['with'] = f"Whose flat is next to {n['mark']}?"; n['without'] = f"Who lives in {n['city']}?"
w = lambda t: set(re.findall(r'[a-z]+', t.lower())); assert not any(w(n["text"]) & w(n["without"]) for n in N)
bad = {x for m, c in PLACES for x in w(c) if len(x) > 3} | {'eiffel', 'colosseum', 'kremlin', 'hermitage', 'alamo', 'york', 'rio'} ; bad -= {'saint', 'louis', 'aires', 'buenos', 'angeles', 'antonio', 'janeiro', 'francisco'}; bad2 = [c.lower() for _, c in PLACES]
ok = [d for d, t in s.texts.items() if not (w(t) & bad) and not any(b in t.lower() for b in bad2)]; print(len(ok), 'abstracts name none of the cities, of', len(s.docs))
HAY = [r.sample(ok, 700) for _ in range(10)]; para = lambda d: s.docs[d]['title'].rstrip('.') + '. ' + s.docs[d]['text'].strip(); cost = lambda d, m={}: m.setdefault(d, C.n_tok(para(d) + '\n\n'))
def prompt(n, L, depth, how, more=()):
    """A text of about L tokens (0: the sentence alone) with the sentence at `depth` (0 first, 1 last), between two abstracts."""
    ids, k = [], 0
    for d in HAY[n['hay']]:
        if k + cost(d) > L: break
        ids.append(d); k += cost(d)
    ps = [para(d) for d in ids]; at = 0
    if ps: c = [0]; [c.append(c[-1] + cost(d)) for d in ids]; at = min(range(len(c)), key=lambda i: abs(c[i] - depth * k))
    ps.insert(at, n['text'])
    q = random.Random(n['id'])
    for m in more: ps.insert(q.randrange(len(ps) + 1), m['text'])
    return 'Text:\n\n' + '\n\n'.join(ps) + f'\n\nQuestion about the text: {n[how]}\nAnswer with the name of one person from the text, nothing else.'
LENGTHS = (0, 1000, 2000, 4000, 8000, 16000, 30000); K = lambda n, *x: '|'.join(map(str, (n['id'],) + x)); J = []
for L in LENGTHS:
    for n in N:
        for how in ('with', 'without'): J.append({'key': K(n, L, how), 'prompt': prompt(n, L, n['depth'], how), 'new': 24})
C.save('A_length2', J)
C.save('A_place', [{'key': K(n, d, how), 'prompt': prompt(n, 30000, d, how), 'new': 24} for d in (0, .5, 1) for n in N for how in ('with', 'without')])
def alike(n): q = random.Random(1000 + n['id']); return q.sample([m for m in N if m['city'] != n['city'] and m['name'].split()[1] != n['name'].split()[1]], 10)
C.save('A_alike', [{'key': K(n, how), 'prompt': prompt(n, 8000, n['depth'], how, alike(n)), 'new': 24} for n in N for how in ('with', 'without')])
# the prompts for Claude (part A4) were written by the first version of this script, with the ending "Answer with the name only. If the text does not say it, answer \"unknown\"."; kept in ~/kb_data/rag/l16/claude_needles.json
if 0: json.dump({K(n, L): prompt(n, L, n['depth'], 'without') for L, m in ((30000, 40), (150000, 20)) for n in N[:m]}, open(f'{C.BIG}/claude_needles.json', 'w'), ensure_ascii=False)
json.dump(N, open(f'{C.OUT}/needles.json', 'w'), indent=0, ensure_ascii=False)
t = [C.n_tok(j['prompt']) for j in J if '|30000|' in j['key']]; print('30k prompts:', min(t), max(t)); assert max(t) < 32500
print([C.n_tok(prompt(N[3], L, .5, 'with')) for L in LENGTHS]); print(prompt(N[7], 1000, .5, 'without')[:200], '...'); print(prompt(N[7], 0, .5, 'without'))
