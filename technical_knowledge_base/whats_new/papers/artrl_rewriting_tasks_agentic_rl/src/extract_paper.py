"""Extract the small inputs this page is built from, out of the arXiv HTML of 2612.21970v1.

  python3 -I extract_paper.py <path to the saved arXiv HTML page>

Run once by hand (it needs the downloaded page, which is not committed); build.sh only reads what it writes:
  inputs/paper_v1.txt     the paper's text (math as its LaTeX alttext, long dashes replaced by --, no author emails)
  inputs/anchors.txt      every section, table, figure and equation anchor of the HTML, one per line (build.sh checks every ax: link)
  inputs/tables_html.json every table as rows of cell texts, in the paper's own order and printed precision
The HTML was fetched from https://arxiv.org/html/2612.21970v1 on 21 December 2026.
"""
import html, json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
src = open(sys.argv[1], encoding='utf-8').read()
src = re.sub(r'<(script|style)[^>]*>.*?</\1>', '', src, flags=re.S)


def math_alt(s):
    return re.sub(r'<math[^>]*alttext="([^"]*)"[^>]*>.*?</math>', lambda m: ' $' + html.unescape(m.group(1)) + '$ ', s, flags=re.S)


def text(s):
    s = math_alt(s)
    s = re.sub(r'<[^>]+>', ' ', s)
    s = html.unescape(s).replace('\u2014', '--').replace('\u2013', '--')
    return re.sub(r'\s+', ' ', s).strip()


# anchors
ids = sorted(set(re.findall(r'id="((?:S\d+|A\d+)(?:\.(?:SS\d+|SSS\d+|Px\d+|T\d+|F\d+|E\d+))*)"', src)))
open(os.path.join(HERE, 'inputs', 'anchors.txt'), 'w').write('\n'.join(ids) + '\n')

# text
t = math_alt(src)
t = re.sub(r'</(p|div|h[1-6]|tr|li|figcaption|caption)>', '\n', t)
t = re.sub(r'</t[dh]>', ' | ', t)
t = re.sub(r'<[^>]+>', '', t)
t = html.unescape(t).replace('\u2014', '--').replace('\u2013', '--')
t = re.sub(r'[ \t]+', ' ', t)
t = re.sub(r'\n\s*\n+', '\n', t)
t = '\n'.join(l for l in t.split('\n') if not re.search(r'[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[a-z]{2,}', l))
a = t.find('Abstract\n')
# the reference list (URLs and names only) and the arXiv page footer are left out
r0, r1 = t.find('\nReferences\n'), t.find('\nAppendix A ')
if 0 < r0 < r1: t = t[:r0] + '\n[References omitted]' + t[r1:]
f = t.find(' Experimental support, please')
if f > 0: t = t[:f]
open(os.path.join(HERE, 'inputs', 'paper_v1.txt'), 'w').write(t[a:] if a > 0 else t)

# tables
tabs = []
for m in re.finditer(r'<figure(?=[^>]*class="ltx_table")[^>]*id="([^"]+)"[^>]*>(.*?)</figure>', src, flags=re.S):
    tid, body = m.group(1), m.group(2)
    cap = re.search(r'<figcaption[^>]*>(.*?)</figcaption>', body, flags=re.S)
    rows = []
    for r in re.findall(r'<tr[^>]*>(.*?)</tr>', body, flags=re.S):
        cells = [text(c) for c in re.findall(r'<t[dh][^>]*>(.*?)</t[dh]>', r, flags=re.S)]
        if any(cells):
            rows.append(cells)
    tabs.append({'id': tid, 'caption': text(cap.group(1)) if cap else '', 'rows': rows})
json.dump(tabs, open(os.path.join(HERE, 'inputs', 'tables_html.json'), 'w'), indent=0, ensure_ascii=False)
print('anchors', len(ids), 'text chars', len(t), 'tables', [(x['id'], len(x['rows'])) for x in tabs])
