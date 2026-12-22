#!/usr/bin/env python3
"""Lesson text: the Reading tab of a built page as plain text, for the newcomer review (explainer-page build/review.md).

Reads div#t-read of index.html in document order with term_order.py's reader (scripts, styles, SVG drawings and
<nav> menus left out, except the core-ideas list; step lists, captions, tables and closed <details> kept), and keeps what a reader needs:
  - a subscript is written after "_" and a superscript after "^" (S_1, R_t+1, γ^k), so S<sub>1</sub> does not
    read as "S1", which once looked like a cell name to the reviewer;
  - the title of every closed aside (<summary>) starts with "[CLOSED ASIDE, optional]", so the reviewer can judge
    the main line on its own and the asides separately (the cold-read prompt in review.md says how).

usage: python3 html_utils/lesson_text.py <page folder or index.html> <out.txt> [--summary <out_summary.txt>]
--summary also writes the lesson's "Summary for later" section (up to the next heading that starts a new block),
which the next lesson's cold read is given as what the reader already knows.
"""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import term_order  # noqa: E402


def lesson_text(page):
    p = Path(page)
    html = (p / 'index.html' if p.is_dir() else p).read_text()
    # the core-ideas list is a <nav> (the reader skips menus), but it is lesson text: read it as a div
    html = re.sub(r'<nav([^>]*core ideas[^>]*)>(.*?)</nav>', r'<div\1>\2</div>', html, flags=re.S)
    # or a bare <nav> holding the dl-core list right after a "core ideas" line (lesson 6)
    html = re.sub(r'<nav([^>]*)>(\s*<ol class="dl-core".*?)</nav>', r'<div\1>\2</div>', html, flags=re.S)
    html = re.sub(r'<sub>', '_', html)
    html = re.sub(r'<sup>', '^', html)
    html = re.sub(r'<summary([^>]*)>', r'<summary\1>[CLOSED ASIDE, optional] ', html)
    r = term_order.ReadText()
    r.feed(html)
    return ''.join(r.out) if all(isinstance(x, str) for x in r.out) else '\n'.join(map(str, r.out))


def summary_part(text):
    m = re.search(r'^Summary for later\s*$', text, re.M)
    if not m:
        return ''
    rest = text[m.start():]
    end = re.search(r'^(The course(?![\'\u2019]s\b)|What is still (missing|broken)|Further reading)\b', rest, re.M)
    return rest[:end.start()] if end else rest


def main():
    a = sys.argv[1:]
    if len(a) < 2:
        sys.exit(__doc__)
    text = lesson_text(a[0])
    Path(a[1]).write_text(text)
    print(f'{a[1]}: {len(text.split())} words, {text.count("[CLOSED ASIDE")} closed asides')
    if '--summary' in a:
        out = a[a.index('--summary') + 1]
        s = summary_part(text)
        Path(out).write_text(s)
        print(f'{out}: {len(s.split())} words' if s else f'{out}: no "Summary for later" heading found')


if __name__ == '__main__':
    main()
