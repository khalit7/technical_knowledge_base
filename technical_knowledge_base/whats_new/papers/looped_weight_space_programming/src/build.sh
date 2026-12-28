#!/bin/sh
R=$(git -C "$(dirname "$0")" rev-parse --show-toplevel 2>/dev/null) && [ -x "$R/.venv/bin/python3" ] && PATH="$R/.venv/bin:$PATH"; export LC_ALL=en_US.UTF-8   # pin repo Python (3.12) and locale (glob order): page hashes depend on both
# Build ../index.html for a paper page. Fail-safe: every JS part in its own <script>, tab wiring last,
# the hidden #jsErr box and global error handler before any script.
# Link macros in the HTML parts:
#   {{text|url}}            external link, new tab
#   {{text|n:<notion id>}}  knowledge base page
#   {{text|ax:<anchor>}}    the paper's arXiv HTML at that anchor (e.g. ax:S3.SS2.SSS1)
#   {{text|tab:<tab>[:id]}} another tab of this page (optionally scrolled to an element)
#   [[<anchor>|label]]      the "in the paper" margin label for a section
#   @@CARD@@                the headline card generated from paper.json
set -e
cd "$(dirname "$0")"
# Everything below runs from the repo alone (inputs/ holds the extracts; see src/README.md).
python3 mk_tables.py > /dev/null
python3 recompute.py > /dev/null || { echo 'recompute.py: a check differs'; exit 1; }
python3 mk_paper.py > /dev/null
python3 - <<'PY'
import html, json, re
P = json.load(open('paper.json'))
AX = 'https://arxiv.org/html/%s%s' % (P['arxiv'], P['arxiv_v'])
HTML = ['00_top.html', '01_css.html', '02_split.html', '02_header.html', '03a_paper.html', '03b_paper.html', '03c_paper.html', '03d_paper.html', '03e_paper.html', '04_run.html', '06_tables.html', '_gen_more.html']
JS = ['10_js_common.js', '_gen_data.js', '21_js_rd_common.js', '30_js_lw_model.js', '31_js_figs.js', '32_js_run.js', '24_js_tables.js', '99_js_tabs.js']
rd = lambda f: open('parts/' + f, encoding='utf-8').read()
ANCH = set(open('inputs/anchors.txt').read().split())
body = ''.join(rd(f) for f in HTML).replace('@@CARD@@', rd('_gen_card.html'))
# numbers from our own runs (inputs/recompute.json, inputs/robust.json), written into the prose at build time
RC = {c['id']: c for c in json.load(open('inputs/recompute.json'))['checks']}
RB = json.load(open('inputs/robust.json'))
if 'ours_mazehard' in RC:
    m = RC['ours_mazehard']['ours']; mr = RC['ours_mazehard_ref']['ours']
    rep = '%s of 1,000 marked a shortest path, %s of them identical to the dataset\'s reference answer cell for cell, with a median of %s loops until the state stopped changing' % (format(m, ','), format(mr, ','), format(int(RC['ours_loops_median']['ours']), ','))
else:
    m, rep = 'PENDING', 'PENDING'   # the Maze-Hard run has not finished; the final build must not contain this
body = body.replace('@@REPRO_SHORT@@', '%s of the 1,000 Maze-Hard test mazes' % (format(m, ',') if m != 'PENDING' else m))
body = body.replace('@@REPRO@@', rep)
bl = {}
for x in RB['blend']: bl.setdefault(x['lam'], []).append(x['solved'])
sup = lambda l: '10<sup>−%d</sup>' % round(-__import__('math').log10(l))
body = body.replace('@@BLEND@@', '; '.join('%d of %d runs solved at λ = %s' % (sum(bl[l]), 3 * RB['mazes'], sup(l)) for l in sorted(bl)))
body = body.replace('@@NOISE@@', '; '.join('%d of %d at σ = %s' % (x['solved'], RB['mazes'], x['sigma']) for x in RB['noise']))
A = lambda u, t: '<a href="%s" target="_blank" rel="noopener noreferrer">%s</a>' % (u, t)
def link(m):
    t, u = m.group(1), m.group(2)
    if u.startswith('tab:'):
        x = u[4:].split(':')
        return '<a href="#" data-tab="%s"%s>%s</a>' % (x[0], (' data-to="%s"' % x[1]) if len(x) > 1 else '', t)
    if u.startswith('n:'): u = 'https://app.notion.com/p/' + u[2:]
    elif u.startswith('ax:'):
        if u[3:] not in ANCH: raise SystemExit('unknown arXiv anchor ' + u)
        u = AX + '#' + u[3:]
    elif not u.startswith('http'): raise SystemExit('bad link target ' + u)
    return A(u, t)
body = re.sub(r'\{\{([^|{}]+)\|([^{}]+)\}\}', link, body)
for m in re.finditer(r'\[\[([A-Za-z0-9.]+)\|', body):
    if m.group(1) not in ANCH: raise SystemExit('unknown margin anchor ' + m.group(1))
body = re.sub(r'\[\[([A-Za-z0-9.]+)\|([^\]]+)\]\]', lambda m: '<a class="where" href="%s#%s" target="_blank" rel="noopener noreferrer" title="Where this is in the paper (arXiv HTML)">%s</a>' % (AX, m.group(1), m.group(2)), body)
out = body + '<div id="jsErr" hidden style="margin:12px 0;padding:10px 12px;border:1px solid #c2703a;border-radius:8px;font:13px/1.5 ui-monospace,Menlo,monospace;white-space:pre-wrap"></div>\n'
out += rd('05z_errbox.js.html')
for f in JS:
    out += '<script>/* %s */\n%s\n</script>\n' % (f, rd(f))
out += '</div></body></html>\n'
for bad, msg in (('{{', 'unexpanded link'), ('[[S', 'unexpanded margin label'), ('\u2014', 'EM DASH FOUND'), ('@@', 'unexpanded placeholder')):
    if bad in out: raise SystemExit(msg + ': ' + out[out.index(bad) - 80:out.index(bad) + 80])
# reading time of The paper tab (230 words a minute) and the resources total
a = out.index('id="t-read"'); b = out.index('id="t-run"')
t = re.sub(r'<script.*?</script>|<style.*?</style>', '', out[a:b], flags=re.S)
closed = ''.join(re.findall(r'<details class="mist">(.*?)</details>', t, flags=re.S))
t = re.sub(r'<details class="mist">.*?</details>', '', t, flags=re.S)
words = lambda x: len(re.sub(r'<[^>]+>', ' ', x).split())
w = words(t); mins = round(w / 230); dmin = round(words(closed) / 230)
fr = out[out.index('id="t-more"'):]
tot = 0
for x in re.findall(r'class="rt">\(([^)]*)\)', fr):
    h = re.search(r'(\d+)h', x); mm = re.search(r'(\d+) ?m(?:in)?\b', x)
    tot += (int(h.group(1)) * 60 if h else 0) + (int(mm.group(1)) if mm else 0)
RDT = json.load(open('reading.json'))  # measured by html_utils/audit_pages.mjs + audit_pages.py (230 wpm) after a build; the build's own count is printed for comparison
out = out.replace('RT_MIN', str(RDT['core'])).replace('DET_MIN', str(RDT['details'])).replace('RES_TIME', '%dh %02dm' % (tot // 60, tot % 60))
open('../index.html', 'w', encoding='utf-8').write(out)
print('header', RDT, '; own count: reading words', w, 'minutes', mins, 'closed details', dmin, 'resources %dh %02dm' % (tot // 60, tot % 60), 'bytes', len(out.encode()))
PY
