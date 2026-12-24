def rrf(lists, k=60):
    """Every list gives each of its names 1 / (k + place)."""
    points = {}
    for ranked in lists:
        for place, name in enumerate(ranked, start=1):
            points[name] = points.get(name, 0) + 1 / (k + place)
    return sorted(points.items(), key=lambda item: -item[1])

def stretch(scores):
    """The lowest score becomes 0, the highest 1."""
    low, high = min(scores.values()), max(scores.values())
    span = (high - low) or 1  # all equal: do not divide by 0
    return {name: (s - low) / span for name, s in scores.items()}

def weighted(words, meaning, w):
    """w: weight of meaning. Not in a list: 0 for that list."""
    # words, meaning: dictionaries, name -> score
    a, b = stretch(words), stretch(meaning)
    total = {}
    for name in {**a, **b}:
        total[name] = (1-w) * a.get(name, 0) + w * b.get(name, 0)
    return sorted(total.items(), key=lambda item: -item[1])
