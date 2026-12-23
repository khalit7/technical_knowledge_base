"""The short-answer metrics of lesson 3, written out so the page can print them (SQuAD's normalisation and F1).

normalize: lowercase, drop punctuation, drop the articles a, an, the, collapse spaces (SQuAD v1.1's evaluate script).
exact_raw: the output equals a reference character for character (after stripping outer spaces).
exact:     the normalised output equals a normalised reference.
contains:  a normalised reference appears inside the normalised output as whole words.
f1:        token-level F1 between output and reference (bag of words), the best over the references.
"""
import re, string
from collections import Counter

ARTICLES = re.compile(r"\b(a|an|the)\b")
PUNCT = set(string.punctuation)


def normalize(s):
    s = s.lower()
    s = "".join(ch for ch in s if ch not in PUNCT)
    s = ARTICLES.sub(" ", s)
    return " ".join(s.split())


def exact_raw(out, refs):
    return int(any(out.strip() == r.strip() for r in refs))


def exact(out, refs):
    return int(any(normalize(out) == normalize(r) for r in refs))


def contains(out, refs):
    o = " " + normalize(out) + " "
    return int(any(normalize(r) and (" " + normalize(r) + " ") in o for r in refs))


def f1_one(out, ref):
    p, g = normalize(out).split(), normalize(ref).split()
    common = Counter(p) & Counter(g)
    same = sum(common.values())
    if same == 0:
        return 0.0, 0.0, 0.0
    prec, rec = same / len(p), same / len(g)
    return 2 * prec * rec / (prec + rec), prec, rec


def f1(out, refs):
    return max(f1_one(out, r)[0] for r in refs)
