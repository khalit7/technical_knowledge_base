"""Lesson 2. Two lists of the same 8 numbers, one of shape (8, 1): the difference is an (8, 8) grid, and the loss is wrong without an error."""
import warnings
import torch
import torch.nn.functional as F

guess = torch.arange(1., 9.)                 # (8,)    1, 2, ... 8
truth = torch.arange(1., 9.).view(8, 1)      # (8, 1)  the same numbers: a perfect guess
print('guess', tuple(guess.shape), ' truth', tuple(truth.shape), ' guess - truth', tuple((guess - truth).shape))
wrong = ((guess - truth) ** 2).mean()
right = ((guess - truth.view(8)) ** 2).mean()
print('mean squared error:', wrong.item(), ' with equal shapes:', right.item())
with warnings.catch_warnings(record=True) as seen:
    warnings.simplefilter('always')
    F.mse_loss(guess, truth)
print('F.mse_loss gives the same number, and warns:', seen[0].category.__name__ + ':', seen[0].message)
assert wrong == 10.5 and right == 0
