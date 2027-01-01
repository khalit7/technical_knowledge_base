"""Stage 4, rule filters: FineWeb's four sets of hand-written rules, in FineWeb's order.
Thresholds and rules are datatrove's (GopherRepetitionFilter, GopherQualityFilter, C4QualityFilter with
filter_no_terminal_punct=False, FineWebQualityFilter). Words and sentences are split with datatrove's own
splitters, so counts match it. The C4 rules also delete lines, so rules() returns the edited text."""
import re
from collections import Counter
from datatrove.utils.text import PUNCTUATION_SET, TERMINAL_PUNCTUATION, split_into_words, split_into_sentences

STOP_WORDS = {"the", "be", "to", "of", "and", "that", "have", "with"}
POLICY = ["terms of use", "privacy policy", "cookie policy", "uses cookies", "use of cookies", "use cookies"]


def duplicates(items):
    """How many items repeat an earlier one, and how many characters those repeats hold."""
    seen, n, chars = set(), 0, 0
    for x in items:
        if x in seen: n, chars = n + 1, chars + len(x)
        else: seen.add(x)
    return n, chars


def gopher_repetition(text):
    paras = re.split(r"\n{2,}", text.strip())
    n, chars = duplicates(paras)
    if n / len(paras) > 0.30: return "gopher rep: duplicate paragraphs"
    if chars / len(text) > 0.20: return "gopher rep: characters in duplicate paragraphs"
    lines = re.split(r"\n+", text)
    n, chars = duplicates(lines)
    if n / len(lines) > 0.30: return "gopher rep: duplicate lines"
    if chars / len(text) > 0.20: return "gopher rep: characters in duplicate lines"
    words = split_into_words(text)
    for k, limit in [(2, 0.20), (3, 0.18), (4, 0.16)]:          # the most frequent k-gram covers too much text
        grams = [" ".join(words[i:i + k]) for i in range(len(words) - k + 1)]
        if grams:
            g, c = Counter(grams).most_common(1)[0]
            if len(g) * c / len(text) > limit: return f"gopher rep: top {k}-gram"
    for k, limit in [(5, 0.15), (6, 0.14), (7, 0.13), (8, 0.12), (9, 0.11), (10, 0.10)]:   # repeated k-grams cover too much
        seen, rep, i = set(), 0, 0
        while i < len(words) - k + 1:
            g = "".join(words[i:i + k])
            if g in seen: rep, i = rep + len(g), i + k
            else: seen.add(g); i += 1
        if rep / len(text) > limit: return f"gopher rep: repeated {k}-grams"


def gopher_quality(text):
    words = split_into_words(text)
    real = [w for w in words if any(ch not in PUNCTUATION_SET for ch in w)]   # words that are not only punctuation
    if len(real) < 50: return "gopher quality: fewer than 50 words"
    if len(real) > 100_000: return "gopher quality: more than 100,000 words"
    mean = sum(map(len, real)) / len(real)
    if not 3 <= mean <= 10: return "gopher quality: mean word length outside 3 to 10"
    if text.count("#") / len(words) > 0.1: return "gopher quality: too many #"
    if (text.count("...") + text.count("\u2026")) / len(words) > 0.1: return "gopher quality: too many ellipses"
    lines = text.splitlines()
    if sum(l.lstrip().startswith(("\u2022", "-")) for l in lines) / len(lines) > 0.9: return "gopher quality: bullet lines"
    if sum(l.rstrip().endswith(("...", "\u2026")) for l in lines) / len(lines) > 0.3: return "gopher quality: lines end in ellipsis"
    if sum(any(c.isalpha() for c in w) for w in words) / len(words) < 0.8: return "gopher quality: too few words with letters"
    if len(STOP_WORDS & set(words)) < 2: return "gopher quality: fewer than 2 stop words"


def c4_lines(text):
    """C4's line rules. Returns (edited text, None) or (None, reason) when the whole page goes."""
    kept, sentences = [], 0
    for line in text.splitlines():
        line = line.strip()
        words = line.split()
        if any(len(w) > 1000 for w in words): continue                       # a line with a 1,000-character word
        line = re.sub(r"\[\d*]|\[edit]|\[citation needed]", "", line)        # wiki citation marks
        if len(words) < 3: continue                                          # lines under 3 words
        low = line.lower()
        if "lorem ipsum" in low: return None, "c4: lorem ipsum"
        if "javascript" in low: continue
        if "{" in line: return None, "c4: curly bracket"
        if any(p in low for p in POLICY): continue                           # cookie and policy notices
        sentences += len(split_into_sentences(line))
        kept.append(line)
    if sentences < 5: return None, "c4: fewer than 5 sentences"
    return "\n".join(kept).strip(), None


def fineweb_quality(text):
    lines = [l for l in text.split("\n") if l.strip()]
    if not lines: return "fineweb: empty"
    if sum(l.endswith(tuple(TERMINAL_PUNCTUATION)) for l in lines) / len(lines) < 0.12: return "fineweb: few lines end in punctuation"
    if sum(len(l) <= 30 for l in lines) / len(lines) > 0.67: return "fineweb: mostly short lines"
    if duplicates(lines)[1] / len(text.replace("\n", "")) > 0.01: return "fineweb: characters in duplicate lines"
    if text.count("\n") / len(split_into_words(text)) > 0.3: return "fineweb: too many line breaks per word"


def rules(text):
    """Return (kept text, "") or (None, reason) for the first rule that removes the page."""
    if not text: return None, "empty"
    reason = gopher_repetition(text) or gopher_quality(text)
    if reason: return None, reason
    text, reason = c4_lines(text)
    if reason: return None, reason
    reason = fineweb_quality(text)
    return (None, reason) if reason else (text, "")
