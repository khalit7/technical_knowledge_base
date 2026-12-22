#!/usr/bin/env python3
"""Is anything in the knowledge base stale? Run when a topic is finished, a page is renamed or moved, or a section id goes.

    python3 html_utils/check_stale.py                 the whole knowledge base
    python3 html_utils/check_stale.py --about <path>  only links INTO pages under this folder, from every page
    python3 html_utils/check_stale.py --in <path>     only links FROM pages under this folder

Reads the built pages (rebuild first) and reports:
  TITLE   a link whose text is a former title of its target (every title a page ever had, from the git history of pages.json)
  ANCHOR  a link to a section id that the target page no longer has
  PAGE    a link to a page id that pages.json does not know (aliases count as known), a relative link to nothing, a page that is not built
  TIME    a reading time quoted for another page that its header no longer says (check_times.py)
and, as NOTES that do not fail and that a person judges: former titles of two words or more left in plain text, and quoted times
that check_times.py cannot match to one page. Old titles in tech-news issues are left alone: an issue is a dated record.
What it cannot see: a quoted section NUMBER, or a sentence about what a page teaches. Search for those when sections are renumbered or moved.
Exit status 1 when there is a TITLE, ANCHOR, PAGE or TIME finding."""
import argparse, html, json, re, subprocess, sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
KB = 'technical_knowledge_base'
ID = r'([0-9a-f]{32}|[0-9a-f]{8}(?:-[0-9a-f]{4}){3}-[0-9a-f]{12})'
HOST = r'(?:https://(?:app|www)\.notion\.(?:com|so)/(?:p/)?|https://khalit7\.github\.io/technical_knowledge_base/p/|n:)'
LINK = re.compile(r'<a\b[^>]*?href=(?P<q>["\'])' + HOST + r'(?:[\w-]*-)?' + ID + r'/?(?:\?[^"\'#]*)?(?:#([^"\']+))?(?P=q)[^>]*>(.*?)</a>', re.S)
JS = re.compile(r'(["\'])((?:(?!\1)[^\n<>]){3,150})\1\s*[,:]\s*(?:["\']?\w+["\']?\s*:\s*)?(?:\w+\()?["\'](' + HOST + r')?' + ID + r'(?:#([\w-]+))?["\']')


ALLOW = {('models_and_training/topic_llm_landscape', 'ai2 (olmo)')}      # the name of a lab on a timeline, not a page title


def entries(text):
    d = json.loads(text)
    return d if isinstance(d, list) else d['pages']


def norm(s):
    s = html.unescape(re.sub(r'<[^>]+>', '', s))
    return re.sub(r',? and ', ', ', re.sub(r'\s+', ' ', s).strip(' .').lower())          # "a, b and c" and "a, b, c" are one title


def bare(s):
    """A link's text or a title without "lesson 3, ", a leading "the" and a trailing "page"; both sides of a comparison go through it."""
    return re.sub(r'^(?:lesson \d+[,:] )?(?:the )?|(?: page)?$', '', s)


def names(title):
    """A title, and its short form before the colon ("Topic: x" keeps its whole form and "x")."""
    t = norm(title)
    return {t, t[7:]} if t.startswith('topic: ') else {t, t.split(':')[0].strip()}


def git(*a):
    return subprocess.run(['git', *a], cwd=ROOT, capture_output=True, text=True, check=True).stdout


def former_titles():
    old = defaultdict(dict)
    for h in git('log', '--format=%H', '--', f'{KB}/pages.json').split():
        try:
            for e in entries(git('show', f'{h}:{KB}/pages.json')):
                if e.get('id'):
                    old[e['id'].replace('-', '')].setdefault(e['title'], h[:9])
        except (ValueError, KeyError):
            continue
    return old


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--about'); ap.add_argument('--in', dest='src')
    a = ap.parse_args()
    clean = lambda p: p and str(p).removeprefix(f'{ROOT}/').rstrip('/').removeprefix('./')
    about, src = clean(a.about), clean(a.src)
    under = lambda path, top: not top or path == top or path.startswith(top + '/') or path.removeprefix(KB + '/').startswith(top.rstrip('/') + '/') or path.removeprefix(KB + '/') == top
    pages = [e for e in entries((ROOT / KB / 'pages.json').read_text()) if e.get('id')]
    by = {}
    for e in pages:
        for i in [e['id'], *e.get('aliases', [])]:
            by[i.replace('-', '')] = e
    if git('rev-parse', '--is-shallow-repository').strip() != 'false':
        sys.exit('check_stale.py needs the full git history (former titles come from it): git fetch --unshallow')
    old = former_titles()
    stale = {}                                                        # id -> former names that are no longer its name
    for i, e in by.items():
        now = names(e['title'])
        for al in e.get('aliases', []):                               # a merged page's own old title is stale too
            old[i].update(old.get(al.replace('-', ''), {}))
        stale[i] = {n for t in old[i] for n in names(t) if not any(re.search(r'\b' + re.escape(bare(n)) + r'\b', m) for m in now)}   # a shortened title is fine
    for top in filter(None, (about, src)):
        if not any(under(e['path'], top) for e in pages):
            ap.error(f'no page is under {top}')
    text = {}

    def built(e):
        f = ROOT / e['path'] / 'index.html'
        if e['path'] not in text:
            text[e['path']] = f.read_text(errors='ignore') if f.exists() else ''
        return text[e['path']]

    def where(e, needle, label=''):
        files = sorted((ROOT / e['path'] / 'src').glob('**/*'), key=lambda f: ('parts' not in f.parts, f))
        for want in ([label] if label else []) + ['']:
            for f in files:
                if f.is_file() and f.suffix in ('.html', '.js', '.json', '.md') and 'review' not in f.parts and f.name != 'ledger.json':
                    for n, line in enumerate(f.read_text(errors='ignore').split('\n'), 1):
                        if needle in line and want in norm(line):
                            return f'{f.relative_to(ROOT / KB)}:{n}'
        return e['path'].removeprefix(KB + '/')

    bad, notes, links, times = defaultdict(set), set(), 0, defaultdict(int)
    for e in pages:
        if not under(e['path'], src):
            continue
        body = built(e)
        if under(e['path'], about) and not body and e.get('status') != 'not_migrated':
            bad['PAGE'].add((e['path'].removeprefix(KB + '/'), 'has no built index.html'))
        for rel in re.findall(r'<a\b[^>]*?href=["\'](\.\.?/[^"\'#?]*)', body):
            if under(e['path'], about) and not (ROOT / e['path'] / rel).exists():
                bad['PAGE'].add((e['path'].removeprefix(KB + '/'), f'relative link to {rel}, which does not exist'))
        if under(e['path'], about):
            for i in re.findall(r'href=["\']n:([0-9a-f]{32})', body):
                bad['PAGE'].add((where(e, 'n:' + i), f'link n:{i} was never turned into an address'))
            words = set(re.findall(r'\bid=\\?["\']?([\w-]+)', body)) | {w for w in re.findall(r'["\'`]([\w-]+[-_])(?:["\'`]|\$\{)', body)}             # an id may be written by a script, so any other mention counts
            for x in sorted(set(re.findall(r'<a\b[^>]*?href=["\']#([\w-]+)["\']', body)) - words):
                if not any(x.startswith(w) for w in words if w[-1] in '-_'):
                    bad['ANCHOR'].add((e['path'].removeprefix(KB + '/'), f'its own link #{x} goes nowhere'))
        found = [(m[2], m[3], m[4], True) for m in LINK.finditer(body)] + [(m[4], m[5], m[2], bool(m[3])) for m in JS.finditer(body)]
        for i, anchor, label, sure in found:
            i = i.replace('-', '')
            links += 1
            t = by.get(i)
            if not t:
                if sure and under(e['path'], about):
                    bad['PAGE'].add((where(e, i), f'no page has the id {i}, linked as "{norm(label)[:70]}"'))
                continue
            if not under(t['path'], about):
                continue
            lab = bare(norm(label))
            hit = [n for n in map(bare, stale[i]) if lab == n or re.match(re.escape(n) + r'(?: page)?(?:\s*[,;:(]| incl)', lab)
                   or len(lab.split()) > 1 and n.startswith((lab + ' ', lab + ',')) and not any(re.search(r'\b' + re.escape(lab) + r'\b', m) for m in names(t['title']))]        # a former title cut short
            if hit and '/tech_news/' not in e['path'] and (e['path'].removeprefix(KB + '/'), lab) not in ALLOW and not any(lab.startswith(n) and len(n) >= max(map(len, hit)) for n in map(bare, names(t['title']))):
                f = (where(e, i, lab), f'"{lab[:80]}" is now "{t["title"]}"')
                bad['TITLE'].add(f)
                times[f] += 1
            if anchor and built(t) and not re.search(r'\bid=\\?["\']?' + re.escape(anchor) + r'(?![\w-])', built(t)):
                bad['ANCHOR'].add((where(e, f'{i}#{anchor}'), f'#{anchor} is not on "{t["title"]}"'))
        plain = norm(re.sub(r'<(script|style)\b.*?</\1>|<a\b.*?</a>', ' ', body, flags=re.S))
        for i, ns in stale.items():
            if under(by[i]['path'], about) and by[i] is not e:
                for n in ns:
                    if len(n) > 14 and ' ' in n and n in plain and not any(n in m for m in names(by[i]['title'])):
                        notes.add((e['path'].removeprefix(KB + '/'), f'plain text "{n[:80]}", a former title of "{by[i]["title"]}"'))
    r = subprocess.run([sys.executable, str(ROOT / 'html_utils/check_times.py')], cwd=ROOT, capture_output=True, text=True, check=True).stdout
    here = [x['title'] for x in pages if under(x['path'], about)]
    for line in r.split('\n'):
        m = re.match(r'(?:AMBIGUOUS )?(?:\S*?' + KB + r'/)?(\S+?): (.+? quotes ".*)', line)
        if m and under(KB + '/' + m[1].split('/src/')[0], src) and (not about or any(m[2].startswith(t + ' quotes') for t in here)):
            (notes if line.startswith('AMBIGUOUS') else bad['TIME']).add((m[1], m[2]))
    for k in ('TITLE', 'ANCHOR', 'PAGE', 'TIME'):
        for w, s in sorted(bad[k]):
            print(f'{k:7}{w}  {s}' + (f' (x{times[w, s]})' if times[w, s] > 1 else ''))
    for w, s in sorted(notes):
        print(f'note   {w}  {s}')
    n = sum(map(len, bad.values()))
    print(f'{links} links on {sum(under(e["path"], src) for e in pages)} pages: ' + ', '.join(f'{len(bad[k])} {k}' for k in ('TITLE', 'ANCHOR', 'PAGE', 'TIME')) + f'; {len(notes)} notes')
    return 1 if n else 0


if __name__ == '__main__':
    sys.exit(main())
