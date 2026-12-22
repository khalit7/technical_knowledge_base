# The opening puzzle and its repair, as printed on the page. Real output: out/puzzle.txt.
# --- 1
import torch

heard = torch.tensor([[1., 0.], [1., 1.], [2., 1.]])    # one row per phrase: times "cat", times "dog"
w     = torch.tensor([[1.], [1.]])                      # one point per cat, one per dog
truth = torch.tensor([1., 2., 3.])                      # how many words each phrase has

pred  = heard @ w                      # line 1: the predictions
error = pred - truth                   # line 2: how far off each one is
loss  = (error ** 2).mean()            # line 3: the mean squared error

print(pred.flatten())
print(loss)
# --- 2
print(pred.shape, truth.shape, error.shape)
print(error)
# --- 3
error = pred.squeeze(-1) - truth       # (3,) minus (3,)
print(error.shape, (error ** 2).mean())
