import math

def recall(ranked, marked, k):
    return len(set(ranked[:k]) & marked) / len(marked)

def precision(ranked, marked, k):
    return len(set(ranked[:k]) & marked) / k

def reciprocal_rank(ranked, marked, k=10):
    for rank, name in enumerate(ranked[:k], start=1):
        if name in marked:
            return 1 / rank
    return 0

def dcg(gains):
    return sum(g / math.log2(rank + 1)
               for rank, g in enumerate(gains, start=1))

def ndcg(ranked, marked, k=10):
    gains = [1 if name in marked else 0 for name in ranked[:k]]
    ideal = [1] * min(len(marked), k)
    return dcg(gains) / dcg(ideal)
