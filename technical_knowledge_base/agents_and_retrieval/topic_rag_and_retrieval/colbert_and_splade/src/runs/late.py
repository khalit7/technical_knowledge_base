"""The code shown in section 4, run as it is printed:  python late.py > late.out      (needs sentence-transformers 6.3)"""
SHOWN = '''
# sentence-transformers 6 or later
from sentence_transformers import MultiVectorEncoder

texts = ["Self-harm rates were more than ten times higher "
         "in female prisoners than in male inmates.",
         "Women prisoners and older prisoners have needs "
         "which are distinct from other prisoners.",
         "The infants were small at birth."]
claim = ("The risk of male prisoners harming themselves "
         "is ten times that of female prisoners.")

name = "answerdotai/answerai-colbert-small-v1"
model = MultiVectorEncoder(name)
# once, before any claim: a table of vectors per text
stored = model.encode_document(texts)
q = model.encode_query(claim)       # 32 rows for this claim

for text, d in zip(texts, stored):
    table = q @ d.T                 # each row, each token
    best = table.max(dim=1).values  # best token per row
    score = round(best.sum().item(), 2)
    print(tuple(d.shape), score, text[:32])
'''
if __name__ == '__main__':
    import enc; _, repo, rev = enc.MODELS['small']; exec(SHOWN.replace(repo, enc.W.snapshot(repo, rev)))      # the same model from the local copy, at the recorded revision
