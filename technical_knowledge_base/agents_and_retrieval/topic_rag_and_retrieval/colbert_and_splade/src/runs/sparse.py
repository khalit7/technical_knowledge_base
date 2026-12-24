"""The code shown in section 6 (the question was picked among eight by looking), run as it is printed:  python sparse.py > sparse.out      (needs sentence-transformers 6.3)"""
SHOWN = '''
# sentence-transformers 6 or later
from sentence_transformers import SparseEncoder

texts = ["The infants were small at birth.",
         "The drug was given to newborns.",
         "Penguins live in Antarctica."]
question = "Which medication is safe for babies?"

name = ("opensearch-project/"
        "opensearch-neural-sparse-encoding-doc-v1")
model = SparseEncoder(name)
index = {}              # word -> [(text number, weight), ...]
for n, text in enumerate(texts):    # before any question
    weights = model.encode_document(text)
    for word, w in model.decode(weights):
        index.setdefault(word, []).append((n, w))

scores = [0.0] * len(texts)
for word, w in model.decode(model.encode_query(question)):
    found = index.get(word, [])
    for n, v in found:              # the loop of lesson 1
        scores[n] += w * v
    shown = [(n, round(v, 2)) for n, v in found]
    print(f"{word:10} {w:.2f}", shown)
print([round(s, 2) for s in scores])
'''
if __name__ == '__main__':
    import enc; _, repo, rev = enc.MODELS['splade-doc']; a, b = repo.split('/'); s = SHOWN.replace(f'"{a}/"', repr(enc.W.snapshot(repo, rev))).replace(f'"{b}"', '""'); assert s != SHOWN; exec(s)      # the same model from the local copy, at the recorded revision
