# The code printed on the page. Its real output is out/blocks.json (made by compute.py); check_numbers.py compares both with the page.
# --- b1
import torch
from torch import nn

length = torch.tensor([1., 2, 3, 4, 4])            # in tens of words
real = torch.tensor([24., 22, 54, 60, 435])        # minutes; the last ticket was left open

lines = {"80 x - 105": (80, -105), "15 x + 9": (15, 9), "20 x - 5": (20, -5)}
print("             MSELoss   L1Loss  HuberLoss")
for name, (w, b) in lines.items():
    guess = w * length + b
    print(f"{name:10} {nn.MSELoss()(guess, real):9.1f} {nn.L1Loss()(guess, real):8.1f}"
          f" {nn.HuberLoss(delta=20)(guess, real):10.1f}")
# --- b2
yes = torch.tensor([1.])                           # an urgent message ...
z = torch.tensor([-6.], requires_grad=True)        # ... and a score that says "surely not"
for name, loss in [("cross-entropy", nn.BCEWithLogitsLoss()(z, yes)),
                   ("squared error", nn.MSELoss()(torch.sigmoid(z), yes))]:
    slope, = torch.autograd.grad(loss, z)
    print(f"{name}: price {loss.item():.3f}, pull on the score {-slope.item():.4f}")

no, z = torch.tensor([0.]), torch.tensor([20.])    # sure and wrong the other way round
print("from the score      ", nn.BCEWithLogitsLoss()(z, no).item())
print("from the probability", nn.BCELoss()(torch.sigmoid(z), no).item())
# --- b3
ce = nn.CrossEntropyLoss                           # two sentences: one word, and three words
q = torch.tensor([[[1/8, 7/8], [1/2, 1/2], [1/2, 1/2]],      # probabilities for two possible words
                  [[1/2, 1/2], [1/2, 1/2], [1/2, 1/2]]])
target = torch.tensor([[0, -100, -100],            # -100 marks padding, which has no right answer
                       [0, 0, 0]])
scores = q.log().flatten(0, 1)                     # ln of the probabilities works as scores
each = ce(reduction="none")(scores, target.flatten()).view(2, 3)
print(each)
print("mean over the 4 real words  ", round(ce()(scores, target.flatten()).item(), 3))
print("mean over all 6 places      ", round(each.mean().item(), 3))
print("mean of the 2 sentence means", round((each.sum(1) / (target >= 0).sum(1)).mean().item(), 3))
