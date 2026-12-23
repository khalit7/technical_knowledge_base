"""The Interview tab from interview.json. Every question and every sentence of an answer is copied from the lesson that it names: check() proves it (check_numbers.py calls it). To change an answer, change the lesson first, then copy its sentence."""
import html, json, os, re
from mk_lessons import flat, FOLDERS, T
from page_text import LS, PARTS, H
IV = json.load(open(H + '/interview.json')); esc = lambda s: html.escape(s, quote=False)
def anchor(n): return [a for a in LS[str(n)]['sections'] if a.endswith('-int')][0]
def tidy(s): return re.sub(r'\s+', ' ', re.sub(r' ([.,;:)])', r'\1', s).replace('( ', '('))
def html_tab():
    o = []
    for i, (name, ls) in enumerate(PARTS, 1):
        qs = [x for x in IV if x['lesson'] in ls]
        if not qs: continue
        o.append(f'<h3 style="--pc:var(--c{i})"><b class="md-n">{i}</b>{esc(name)}</h3><div class="md-qa">')
        for x in qs: o.append(f'<details><summary>{esc(x["q"])}</summary><p>{esc(" ".join(x["a"]))} <span class="small">(<<{x["lesson"]}#{anchor(x["lesson"])}>>)</span></p></details>')
        o.append('</div>')
    return '\n'.join(o)
def check():
    bad = []
    for n in {x['lesson'] for x in IV}:
        h = open(os.path.join(T, FOLDERS[n], 'index.html')).read(); i = h.index(f'id="{anchor(n)}"'); t = tidy(flat(h[i:h.index('</section>', i)]))
        bad += [f'lesson {n}: not in its Interview questions: {s[:90]}' for x in IV if x['lesson'] == n for s in [x['q']] + x['a'] if tidy(s) not in t]
    return bad
