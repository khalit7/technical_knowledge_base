"""Stage 5, exact deduplication: pages whose text is identical (after trimming spaces and lower-casing) are one page.
The first copy (lowest id) is kept; the others are removed."""
import hashlib


def text_hash(text):
    return hashlib.sha1(" ".join(text.lower().split()).encode()).hexdigest()


def exact_dedup(docs):
    """docs: (id, text) pairs in id order. Returns kept ids and (id, reason) for removed ones."""
    first, kept, removed = {}, [], []
    for doc, text in docs:
        h = text_hash(text)
        if h in first: removed.append((doc, f"same text as {first[h]}"))
        else: first[h] = doc; kept.append(doc)
    return kept, removed
