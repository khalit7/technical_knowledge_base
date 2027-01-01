"""Stage 7, quality filter: keep the 10% of pages that a classifier finds most like good writing.
The classifier is DCLM's fastText model (word bigrams), trained by the DCLM team to tell instruction data
(OpenHermes 2.5) and Reddit ELI5 answers from ordinary web text (RefinedWeb). It was not trained on our
reference sets, so it cannot win on them by construction. DCLM-baseline kept its top 10% the same way."""
import os
import fasttext

MODEL = os.path.join(os.path.expanduser(os.environ.get("DC_WORLD", "~/kb_data/data/world")), "models", "dclm_oh_eli5.bin")


def load_classifier():
    fasttext.FastText.eprint = lambda *a, **k: None
    return fasttext.load_model(MODEL)


def quality_score(text, clf):
    """Probability that the page looks like the good side (label __label__hq)."""
    labels, probs = clf.predict(text.replace("\n", " "), k=2)
    return float(dict(zip(labels, probs)).get("__label__hq", 0.0))


def top_fraction(ids, scores, keep=0.10):
    """Keep the ids whose score is in the top `keep` share; the cut is the score at that rank."""
    order = sorted(range(len(ids)), key=lambda i: (-scores[i], ids[i]))
    n = round(len(ids) * keep)
    cut = scores[order[n - 1]]
    kept = sorted(ids[i] for i in order[:n])
    removed = [(ids[i], f"quality {scores[i]:.3f} below the top-10% cut {cut:.3f}") for i in order[n:]]
    return kept, removed
