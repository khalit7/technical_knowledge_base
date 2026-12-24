"""A tensor on the card plus one in ordinary memory: without dimensions, with one dimension, and a plain number. Run on card 0 (RTX 5090), torch 2.16.0."""
import torch
a=torch.tensor([1.,2.],device='cuda')
print((a+torch.tensor(1.)))
for f in [lambda:a+torch.tensor([1.]), lambda:a+torch.ones(2)]:
    try: print(f())
    except Exception as e: print(type(e).__name__,str(e)[:100])
print(a+1)
