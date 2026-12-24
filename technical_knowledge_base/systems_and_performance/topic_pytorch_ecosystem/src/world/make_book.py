"""Writes book.txt: the whole of Alice in Wonderland in the plain characters of ../model/data.txt.

    python make_book.py FOLDER_WITH_pg11.txt     (from https://www.gutenberg.org/cache/epub/11/pg11.txt)
"""
import hashlib, os, re, sys
HERE = os.path.dirname(os.path.abspath(__file__))
RAW_SHA256 = '01b38ea4c710a84bc18d0bd41271a5a1a92b94e97b2812f4dece97d4a694725e'
PLAIN = {'\u201c': '"', '\u201d': '"', '\u2018': "'", '\u2019': "'", '\u2014': '--', '\u00f9': 'u', '_': '', '*': '', '[': '(', ']': ')'}


def plain(raw):
    text = raw.decode('utf-8-sig').replace('\r\n', '\n')
    text = text[text.index('Alice was beginning'):text.index('*** END OF THE PROJECT')]    # the story only: no licence, no contents page
    text = text[:text.rindex('THE END')]
    for a, b in PLAIN.items():
        text = text.replace(a, b)
    blocks = [' '.join(b.split()) for b in re.split(r'\n\s*\n', text)]                      # one line per paragraph, as in data.txt
    return '\n\n'.join(b for b in blocks if b) + '\n'


if __name__ == '__main__':
    raw = open(os.path.join(sys.argv[1], 'pg11.txt'), 'rb').read()
    assert hashlib.sha256(raw).hexdigest() == RAW_SHA256, 'another edition of the file'
    text = plain(raw)
    open(os.path.join(HERE, 'book.txt'), 'w', encoding='ascii').write(text)
    print(len(text), 'characters,', len(set(text)), 'different; sha256', hashlib.sha256(text.encode()).hexdigest())
    first = open(os.path.join(HERE, '../model/data.txt'), encoding='ascii').read()
    n = next((i for i, (a, b) in enumerate(zip(text, first)) if a != b), min(len(text), len(first)))
    print('the same as data.txt for the first', n, 'of its', len(first), 'characters:', repr(first[n-20:n+20]), repr(text[n-20:n+20]))
