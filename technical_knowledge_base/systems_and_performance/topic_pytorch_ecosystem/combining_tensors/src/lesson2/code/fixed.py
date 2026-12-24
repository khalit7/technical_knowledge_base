import torch

guess = torch.tensor([1., 2., 3., 4., 5., 6., 7., 8.])
truth = guess.reshape(8, 1)              # as in the puzzle
print(guess.shape, truth.shape, (guess - truth).shape)

truth = truth.squeeze(1)                 # (8, 1) becomes (8,)
assert guess.shape == truth.shape, (guess.shape, truth.shape)
print(((guess - truth) ** 2).mean())
