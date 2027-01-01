"""Stage 3, language identification: keep English pages, as FineWeb did.
fastText's lid.176 model reads the text (newlines turned into spaces) and gives a probability per language;
a page is kept when English scores above 0.65."""
import os
import fasttext

MODEL = os.path.join(os.path.expanduser(os.environ.get("DC_WORLD", "~/kb_data/data/world")), "models", "lid.176.bin")


def load_lid():
    fasttext.FastText.eprint = lambda *a, **k: None          # silence a deprecation notice
    return fasttext.load_model(MODEL)


def identify(text, lid):
    """Most likely language, its probability, and the probability of English."""
    labels, probs = lid.predict(text.replace("\n", " "), k=-1)
    scores = {l.replace("__label__", ""): float(p) for l, p in zip(labels, probs)}
    top = max(scores, key=scores.get)
    return top, scores[top], scores.get("en", 0.0)


def language_filter(text, lid, threshold=0.65):
    top, p, p_en = identify(text, lid)
    return (True, "") if p_en > threshold else (False, f"not English ({top} {p:.2f})" if top != "en" else f"English only {p_en:.2f}")
