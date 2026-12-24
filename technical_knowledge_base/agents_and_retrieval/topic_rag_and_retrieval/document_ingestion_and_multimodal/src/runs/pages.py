"""Step 1. Papers, pages, questions (PLAN.md). Reads ccby.json (match_titles.py), fetches each paper's record, XML and PDF from PMC's open data bucket, picks the page and the three cells.
Writes pages.json, pdf/<version>/<id>.pdf (one page each), png/<version>/<id>.png and sources_pages.json. CPU. Usage: python pages.py [dev pages] [test pages]"""
import ctypes, hashlib, io, json, os, random, re, sys, urllib.request
import numpy as np, pypdfium2 as pdfium, pypdfium2.raw as raw
from lxml import etree
from PIL import Image, ImageFilter
from common import *
DEV, TEST = (int(x) for x in (sys.argv[1:3] or (10, 150))); B = 'https://pmc-oa-opendata.s3.amazonaws.com/'
def get(key):
    f = path('raw', key.replace('/', '_'))
    if not os.path.exists(f):
        os.makedirs(path('raw'), exist_ok=True)
        try:
            for t in range(6):
                try: d = urllib.request.urlopen(B + key, timeout=60).read(); break
                except (urllib.error.URLError, TimeoutError, ConnectionError) as e:
                    if isinstance(e, urllib.error.HTTPError): raise
                    import time; time.sleep(5 * (t + 1))
            else: raise SystemExit("no network")
        except urllib.error.HTTPError as e:
            if e.code in (403, 404): return None
            raise
        open(f, 'wb').write(d)
    return open(f, 'rb').read()
tag = lambda e: etree.QName(e).localname if isinstance(e.tag, str) else ''
def text(e, drop=('xref', 'table-wrap', 'fig', 'inline-formula', 'disp-formula', 'tex-math', 'fn', 'supplementary-material')):
    """The words of an element; citations, notes and formulas left out."""
    out = [e.text or '']
    for c in e:
        if tag(c) and not (tag(c) in drop and not (tag(c) == 'xref' and c.get('ref-type') in ('fig', 'table', 'sec'))): out.append(text(c, drop))
        out.append(c.tail or '')
    return ''.join(out)
def plain(c):
    """A cell's words without its note marks (a raised letter or sign, a link to a table note)."""
    def f(e):
        out = [e.text or '']
        for x in e:
            t = ''.join(x.itertext()).strip()
            if not (tag(x) in ('sup', 'xref') and re.fullmatch(r'[a-z*\u2020\u2021\u00a7\u00b6#\u2016|, ]{1,4}', t)) and tag(x) != 'tex-math': out.append((' ' if tag(x) == 'break' else '') + f(x))
            out.append(x.tail or '')
        return ''.join(out)
    return f(c)
clean = lambda s: re.sub(r'\s+', ' ', s).strip()
def grid(t):
    """(header rows, body rows, marked cells) of a JATS table; a cell is marked when it holds a superscript, a note or a formula."""
    def rows(part):
        out = []
        for tr in part:
            if tag(tr) == 'tr': out.append([((clean(plain(c)), bool(c.xpath('.//*[local-name()="sup" or local-name()="xref" or local-name()="inline-formula" or local-name()="break"]'))), int(c.get('rowspan') or 1), int(c.get('colspan') or 1)) for c in tr if tag(c) in ('td', 'th')])
        return out
    heads = [r for p in t if tag(p) == 'thead' for r in rows(p)]; body = [r for p in t if tag(p) == 'tbody' for r in rows(p)]
    def fl(rs):
        g, h = {}, len(rs)
        for r, row in enumerate(rs):
            c = 0
            for x, rsp, cs in row:
                while (r, c) in g: c += 1
                for i in range(rsp):
                    for j in range(cs):
                        if r + i < h: g[(r + i, c + j)] = x
                c += cs
        w = max((c for _, c in g), default=-1) + 1
        return [[g.get((r, c)) for c in range(w)] for r in range(h)]
    return fl(heads), fl(body)
def page_text(p):
    t = p.get_textpage().get_text_bounded(); t = re.sub('[\ufffe\u00ad\x02]\\s*', '', t)
    return re.sub(r'(?<=[a-z])-\r?\n(?=[a-z])', '', t)
def upright(p):
    tp = p.get_textpage(); n = tp.count_chars(); a = [raw.FPDFText_GetCharAngle(tp, i) for i in range(0, n, 7)]
    return np.mean([min(x % 6.2832, 6.2832 - x % 6.2832) < .1 for x in a]) > .85 if a else False
def cells(head, body):
    """The cells a question may ask for."""
    w = len(head[0]); col = []
    for c in range(w):
        seen = []
        for r in head:
            x = r[c][0] if r[c] else ''
            if x and x not in seen: seen.append(x)
        col.append(' / '.join(seen))
    lab = [(r[0][0] if r[0] else '') for r in body]; vals = [x[0] for r in body for x in r[1:] if x]; ok = []
    for r, row in enumerate(body):
        if not re.search('[A-Za-z]{2}', lab[r]) or lab.count(lab[r]) > 1 or len(lab[r]) > 90: continue
        for c in range(1, w):
            x = row[c]
            if x and not x[1] and NUM.search(x[0]) and sum(ch.isdigit() for ch in x[0]) >= 2 and len(x[0]) <= 24 and vals.count(x[0]) == 1 and re.search('[A-Za-z]{2}', col[c]) and col.count(col[c]) == 1 and len(col[c]) <= 90:
                ok.append((r, c))
    return col, lab, ok
def md(head, col, body, cap):
    e = lambda s: s.replace('|', '\\|'); out = [cap, '', '| ' + ' | '.join(map(e, col)) + ' |', '|' + '---|' * len(col)]
    return '\n'.join(out + ['| ' + ' | '.join(e(x[0]) if x else '' for x in r) + ' |' for r in body])
def htm(head, body, cap):
    f = lambda rs, t: ''.join('<tr>' + ''.join(f'<{t}>{x[0] if x else ""}</{t}>' for x in r) + '</tr>\n' for r in rs)
    return cap + '\n<table>\n' + f(head, 'th') + f(body, 'td') + '</table>'
def scan(img, rng):
    """A page turned into a bad office scan: grey, turned up to 1.5 degrees, blurred, a shadow, noise, 110 dpi, JPEG quality 35."""
    img = img.convert('L').rotate(rng.uniform(.4, 1.5) * rng.choice([-1, 1]), resample=Image.BICUBIC, fillcolor=255)
    img = img.resize((round(img.width * 110 / 200), round(img.height * 110 / 200)), Image.LANCZOS).filter(ImageFilter.GaussianBlur(.6)); a = np.asarray(img, float); h, w = a.shape
    yy, xx = np.mgrid[0:h, 0:w]; t = rng.uniform(0, 6.28); g = (np.cos(t) * xx / w + np.sin(t) * yy / h); g = (g - g.min()) / (g.max() - g.min())
    a = 25 + a * .82; a = a * (1 - .22 * g) + np.random.default_rng(rng.randrange(1 << 30)).normal(0, 9, a.shape)
    b = io.BytesIO(); Image.fromarray(a.clip(0, 255).astype('uint8')).save(b, 'JPEG', quality=35, dpi=(110, 110)); return b.getvalue()

cc = load('ccby.json'); order = sorted(cc, key=int); random.Random(10).shuffle(order); pages, skip, src = [], {}, {}
def no(why): skip[why] = skip.get(why, 0) + 1
for n, k in enumerate(order):
    pm = cc[k]['pmcid']; rec = None
    for v in (1, 2, 3):
        j = get(f'{pm}.{v}/{pm}.{v}.json')
        if j: rec, ver = json.loads(j), v; break
    if not rec or rec.get('license_code') != 'CC BY' or rec.get('is_manuscript') or not rec.get('pdf_url'): no('no CC BY record with a PDF'); continue
    x = get(f'{pm}.{ver}/{pm}.{ver}.xml')
    if not x or b'<table-wrap' not in x or b'<thead' not in x: no('no table with a header in the XML'); continue
    d = get(f'{pm}.{ver}/{pm}.{ver}.pdf')
    if not d: no('file missing'); continue
    root = etree.fromstring(x, etree.XMLParser(resolve_entities=False, no_network=True, huge_tree=True, recover=True)); pdf = pdfium.PdfDocument(d); T = [page_text(p) for p in pdf]; S = [set(shingles(words(t))) for t in T]; W = [words(t) for t in T]
    rng = random.Random(f'10-{k}'); founds = []; why = 'no table that qualifies'
    for tw in root.iter('{*}table-wrap'):
        t = tw.find('.//{*}table'); lb, cp = tw.find('{*}label'), tw.find('{*}caption')
        if t is None or lb is None or cp is None: continue
        title = clean(text(cp[0], ('xref',))) if len(cp) else ''; title = title.rstrip('.'); head, body = grid(t)
        if not title or len(title) > 200 or not head or len(body) < 3 or len(head[0]) < 3 or any(len(r) != len(head[0]) or None in r for r in head + body): continue
        col, lab, ok = cells(head, body)
        if len(ok) < 6: continue
        toks = [w for r in head + body for c in r if c for w in words(c[0])]; best = max(range(len(T)), key=lambda i: sum(w in set(W[i]) for w in toks) / len(toks)); cov = sum(w in set(W[best]) for w in toks) / len(toks)
        if cov < .95 or not re.search(re.escape(re.sub(r'\W', '', clean(text(lb)))), re.sub(r'\W', '', T[best]), re.I): why = 'table not whole on one page'; continue
        p = pdf[best]
        if p.get_width() > p.get_height() or not upright(p): why = 'page turned'; continue
        founds += [(tw, title, clean(text(lb)).rstrip('.'), head, body, col, lab, ok, best)] if best not in [f[-1] for f in founds] else []
        if len(founds) == 2: break
    if not founds: no(why)
    for nth, found in enumerate(founds):
        tw, title, label, head, body, col, lab, ok, pg = found; full = clean(text(tw.find('{*}caption'), ('xref',)))
        # the page's own text, from the XML, in the paper's order
        parts, html_parts, whole = [], [], []; cap = f'{label}. {full}'; st = S[pg]
        art = root.xpath('//*[local-name()="article-meta"]//*[local-name()="abstract"]//*[local-name()="p" or local-name()="title"] | //*[local-name()="body"]//*[local-name()="p" or local-name()="title" or local-name()="table-wrap"] | //*[local-name()="floats-group" or local-name()="back"]//*[local-name()="table-wrap"]')   # some papers keep their tables outside the body
        for e in art:
            anc = {tag(a) for a in e.iterancestors()}
            if tag(e) == 'table-wrap':
                if e is tw: parts.append(md(head, col, body, cap)); html_parts.append(htm(head, body, cap)); continue
                t2 = e.find('.//{*}table')
                if t2 is None: continue
                h2, b2 = grid(t2); tk = [w for r in h2 + b2 for c in r if c for w in words(c[0])]; cp2 = clean(text(e.find('{*}label')) if e.find('{*}label') is not None else '') + '. ' + clean(text(e.find('{*}caption'), ('xref',)) if e.find('{*}caption') is not None else '')
                if tk and sum(w in set(W[pg]) for w in tk) / len(tk) > .95 and coverage(cp2, st) > .8 and (h2 or b2):
                    c2 = cells(h2, b2)[0] if h2 and b2 and len(h2[0]) == len(b2[0]) else [''] * len(b2[0] if b2 else h2[0]); parts.append(md(h2, c2, b2, cp2)); html_parts.append(htm(h2, b2, cp2))
                continue
            if 'table-wrap' in anc or ('p' in anc): continue
            s = clean(text(e)); ws = words(s)
            if not ws: continue
            if tag(e) == 'title':
                if len(ws) >= 3 and coverage(s, st) == 1: parts.append('## ' + s); html_parts.append('## ' + s)
                continue
            c = coverage(s, st)
            if c >= .85: parts.append(s); html_parts.append(s); whole += [s] if len(ws) >= 25 else []
            elif c > .02:
                here = ' '.join(z for z in re.split(r'(?<=[.!?]) (?=[A-Z(])', s) if len(words(z)) > 4 and coverage(z, st) >= .7)
                if here: parts.append(here); html_parts.append(here)
        qs = [{'r': r, 'c': c, 'row': lab[r], 'col': col[c], 'value': body[r][c][0]} for r, c in rng.sample(ok, 3)]; id = f'{pm}' + ('b' if nth else '')
        for i, q in enumerate(qs): q.update(id=f'{id}-{i}', question=f'In the table "{title}", what is the value in the row "{q["row"]}" and the column "{q["col"]}"?')
        assert any(cap in x for x in parts), id                               # the perfect text holds the table that is asked about
        one = pdfium.PdfDocument.new(); one.import_pages(pdf, [pg]); os.makedirs(path('pdf/digital'), exist_ok=True); os.makedirs(path('png/digital'), exist_ok=True); os.makedirs(path('pdf/scan'), exist_ok=True); os.makedirs(path('png/scan'), exist_ok=True); one.save(path('pdf/digital', id + '.pdf'))
        im = pdfium.PdfDocument(path('pdf/digital', id + '.pdf'))[0].render(scale=200 / 72).to_pil().convert('RGB'); im.save(path('png/digital', id + '.png')); j = scan(im, rng); sc = Image.open(io.BytesIO(j)); sc.convert('RGB').save(path('png/scan', id + '.png')); sc.save(path('pdf/scan', id + '.pdf'), 'PDF', resolution=110)
        pages.append({'id': id, 'doc': k, 'title': rec['title'], 'citation': rec['citation'], 'page': pg + 1, 'pages': len(T), 'nth': nth, 'paper': pm, 'label': label, 'table_title': title, 'grid': {'head': [[c[0] for c in r] for r in head], 'col': col, 'body': [[c[0] for c in r] for r in body]},
                      'truth': '\n\n'.join(parts), 'truth_html': '\n\n'.join(html_parts), 'paragraphs': whole, 'layer': T[pg], 'questions': qs, 'sections': []})
        src[id] = {'paper': pm, 'title': rec['title'], 'citation': rec['citation'], 'licence': rec['license_code'], 'version': f'{pm}.{ver}', 'page': pg + 1, 'sha256 pdf': hashlib.sha256(d).hexdigest(), 'sha256 xml': hashlib.sha256(x).hexdigest()}
        if len(pages) % 20 == 0: print(len(pages), 'pages from', n + 1, 'papers', skip, flush=True)
first = [p for p in pages if not p['nth']]; dev = [p for p in first[:DEV]]; test = (first[DEV:] + [p for p in pages if p['nth'] and p['paper'] not in {d['paper'] for d in dev}])[:TEST]; pages = dev + test
OUT = {'PMC5388857', 'PMC5388856'}   # their tables run over several pages (the word test above let them through: the same numbers come again and again), so the cells asked for are not on the page; found with check_onpage.py
for p in pages: p['set'] = 'dev' if p in dev else 'out' if p['id'] in OUT else 'test'
print(len(first), 'papers with a page;', len(test), 'test pages from', len({p['paper'] for p in test}), 'papers')
save('pages.json', pages); save('sources_pages.json', src); print(len(pages), 'pages', len(cc), 'CC BY papers, tried', n + 1, skip, 'whole paragraphs', sum(len(p['paragraphs']) for p in pages if p['set'] == 'test'))
save('pages_log.json', {'cc_by': len(cc), 'tried': n + 1, 'skipped': skip})
