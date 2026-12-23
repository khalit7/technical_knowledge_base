"""Lesson 1: a search engine by words, built in the lesson's own steps. Plain Python, no libraries (the stems come from the world's words()).
build_index and search are printed on the page (section 8); the other functions are the steps before them."""
import math


# --- on the page: begin
def build_index(passages, words):                  # once, before any claim
    post, length = {}, {}
    for name, text in passages.items():
        ws = words(text)                           # lower case, cut, no stop words, stems
        length[name] = len(ws)
        for w in ws:
            postings = post.setdefault(w, {})      # this word's list: {passage: how often}
            postings[name] = postings.get(name, 0) + 1
    return post, length, sum(length.values()) / len(length)

def search(claim, index, words, k=3, k1=0.9, b=0.4):  # for every claim
    post, length, average = index
    score = {}                                     # one running sum per passage we meet
    for w in words(claim):
        postings = post.get(w, {})                 # the only lists that are read
        n = len(postings)
        idf = math.log(1 + (len(length) - n + 0.5) / (n + 0.5))
        for name, tf in postings.items():
            brake = k1 * (1 - b + b * length[name] / average)
            score[name] = score.get(name, 0) + idf * tf * (k1 + 1) / (tf + brake)
    return sorted(score.items(), key=lambda x: -x[1])[:k]
# --- on the page: end


def scan(claim, passages, words):
    """Section 1: read every passage for every claim; the score is the number of claim words found."""
    want = words(claim); out = []
    for name, text in passages.items():
        have = set(words(text)); out.append((name, sum(w in have for w in want)))
    return sorted(out, key=lambda x: -x[1])
