import torch
import torch.nn.functional as F

x = torch.tensor([[2, 0, 0, 1], [0, 2, 0, 0]])   # now: seeh, esee
y = torch.tensor([[0, 0, 1, 0], [2, 0, 0, 2]])   # next: eehe, sees


def new_table():                                 # lesson 0's nine scores
    return torch.tensor([[1., 6., 3.], [2., 1., 2.], [3., 4., 1.]]).log()


def loss_of(table, x=x, y=y):                    # the forward pass
    scores = table[x]                            # 3 scores a place
    # softmax, then -ln, then the mean, in one call:
    return F.cross_entropy(scores.reshape(-1, 3), y.reshape(-1))
