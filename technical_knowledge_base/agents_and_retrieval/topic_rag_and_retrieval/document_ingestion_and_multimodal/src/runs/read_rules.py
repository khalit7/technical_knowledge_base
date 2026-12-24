"""Step 2a. The two rule-based readers on every page, CPU, one thread. Writes read/<reader>_<version>.json {page id: {text, seconds}}."""
import io, time, pypdf, pdfplumber
from common import *
P = load('pages.json')
def a(f): return pypdf.PdfReader(f).pages[0].extract_text()
def b(f):
    with pdfplumber.open(f) as d: return d.pages[0].extract_text()
for name, fn in (('pypdf', a), ('pdfplumber', b)):
    for v in VERSIONS:
        out = {}
        for p in P:
            d = io.BytesIO(open(path(f'pdf/{v}/{p["id"]}.pdf'), 'rb').read()); t = time.perf_counter(); x = fn(d) or ''; out[p['id']] = {'text': x, 'seconds': time.perf_counter() - t}
        save(f'read/{name}_{v}.json', out); print(name, v, sum(bool(x['text'].strip()) for x in out.values()), 'pages with text,', round(sorted(x['seconds'] for x in out.values())[len(out) // 2], 4), 's per page (median)')
