import torch

scores = torch.tensor([0., 2., 1.])            # the usual kind
whole = torch.tensor([0, 2, 1])                # typed without points
sparse = scores.to_sparse()                    # stores no zeros

for t in (scores, whole, sparse):
    try:
        print(torch.softmax(t, dim=0))
    except NotImplementedError as err:
        print("NotImplementedError:", str(err)[:80])
