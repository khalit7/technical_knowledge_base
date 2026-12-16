#!/usr/bin/env python3
"""Term order: is every term and symbol of a lesson defined before it is first used?

A lesson keeps its terms in src/terms.json, a list of objects:
  {"term": "step size", "use": "\\bα\\b|step size", "def": "α, the step size"}
- "use": a regular expression matching any use of the term (symbol or words), case sensitive;
- "def": a phrase (plain text, not a regex) that appears where the lesson defines it.
The check reads the Reading tab (div#t-read) of the built index.html in document order, with the text of
scripts, styles, SVG drawings and <nav> elements (the section menu, the opening's core ideas by name) left out
but step lists, captions, tables and closed <details> included, and
reports every term whose first use comes before its definition, every definition phrase not found, and every
term never used. Terms taught by an earlier lesson are listed too: a lesson re-defines each foundation in a
clause where it first uses it (teaching-contract.md, How terms are introduced).

usage: python3 html_utils/term_order.py <page folder or index.html> [--terms path/to/terms.json]
exit status 1 when a problem is found.
"""
import json, re, sys
from html.parser import HTMLParser
from pathlib import Path


class ReadText(HTMLParser):
    SKIP = {'script', 'style', 'svg', 'annotation', 'nav'}   # nav: section menus and the opening's list of core ideas by name
    BLOCK = {'p', 'li', 'h1', 'h2', 'h3', 'h4', 'td', 'th', 'figcaption', 'summary', 'div', 'section', 'tr', 'dt', 'dd'}

    def __init__(self):
        super().__init__()
        self.depth = 0      # depth inside div#t-read (0 = outside)
        self.skip = 0
        self.out = []

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if self.depth == 0:
            if tag == 'div' and a.get('id') == 't-read':
                self.depth = 1
            return
        if tag == 'div':
            self.depth += 1
        if tag in self.SKIP:
            self.skip += 1
        if tag in self.BLOCK:
            self.out.append('\n')

    def handle_endtag(self, tag):
        if self.depth == 0:
            return
        if tag in self.SKIP:
            self.skip -= 1
        if tag == 'div':
            self.depth -= 1

    def handle_data(self, data):
        if self.depth and not self.skip:
            self.out.append(data)


def main():
    args = sys.argv[1:]
    if not args:
        print(__doc__)
        sys.exit(2)
    p = Path(args[0])
    page = p / 'index.html' if p.is_dir() else p
    terms_path = Path(args[args.index('--terms') + 1]) if '--terms' in args else page.parent / 'src' / 'terms.json'
    terms = json.loads(terms_path.read_text())
    r = ReadText()
    r.feed(page.read_text())
    text = re.sub('[ \t\u00a0]+', ' ', ''.join(r.out))
    if not text.strip():
        print('no Reading tab text found (div#t-read)')
        sys.exit(1)
    flat = text.replace('\n', ' ')  # same offsets; lets a phrase match across blocks
    problems = 0
    for t in terms:
        name = t['term']
        m = re.search(t['use'], flat)
        d = flat.find(t['def'])
        if d < 0:
            problems += 1
            print(f'NO DEFINITION  {name}: phrase not found: "{t["def"]}"')
            continue
        if not m:
            print(f'unused         {name}')
            continue
        if m.start() < d:
            problems += 1
            line = text[:m.start()].count('\n') + 1
            ctx = text[max(0, m.start() - 70):m.start() + 50].replace('\n', ' ')
            print(f'USED BEFORE DEFINED  {name}: first use (block {line}) "...{ctx}..."')
    print(f'term order: {len(terms)} terms, {problems} problems')
    sys.exit(1 if problems else 0)


if __name__ == '__main__':
    main()
