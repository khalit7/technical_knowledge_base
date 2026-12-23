"""The program shown in section 2, run as it stands (GPU, 1 minute):  python -B tiny_rag.py > out/tiny_rag.txt
The page shows what is below the line "# shown". search is the course's BM25 (lesson 1 writes it), wren the model's generate call."""
import os, sys
os.chdir(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, '../world')
import ragw, tiny
bm25 = ragw.BM25(tiny.TEXTS); model = ragw.Wren()
def search(claim, k): return [f"{tiny.P[n]['title'].rstrip('.')}. {tiny.P[n]['text']}" for n, _ in bm25.search(claim, k)]
def wren(prompt): return model.answer([prompt], log=False)[0]['answer']
# shown
claim = "The risk of male prisoners harming themselves is ten times that of female prisoners."

from_memory = f"""Is the following scientific claim supported or contradicted by scientific evidence?
Claim: {claim}
Answer in one or two sentences, starting with "Supported", "Contradicted" or "Unable to answer"."""
print(wren(from_memory))

# 1. find
found = search(claim, k=3)
passages = "\n\n".join(f"passage {i}: {p}" for i, p in enumerate(found, 1))
# 2. put into the prompt
with_passages = f"""Is the following scientific claim supported or contradicted by the passages?
Claim: {claim}
Answer in one or two sentences, starting with "Supported", "Contradicted" or "Unable to answer based on given passages", and name the passage you rely on.
Bear in mind that your response should be strictly based on the following three passages:
{passages}"""
# 3. answer
print(wren(with_passages))
