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
