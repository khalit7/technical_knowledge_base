# The code printed on the page (section "Build it"). Its real output is out/build_it.txt; check_numbers.py compares both with the page.
# --- 1
import numpy as np

def softmax(z):
    e = np.exp(z)                                 # e to every score: always positive
    return e / e.sum(axis=-1, keepdims=True)      # divide by the row's total

def losses(z, y):
    q = softmax(z)
    return -np.log(q[np.arange(len(y)), y])       # minus ln of the true word's probability

z = np.array([[2., 1., 0.]])                      # scores for cat, dog, sat
y = np.array([2])                                 # the true word: sat (counting from 0)
print(softmax(z).round(3), losses(z, y).round(3))
# --- 2
import torch
import torch.nn.functional as F

theirs = F.cross_entropy(torch.tensor(z), torch.tensor(y))
print(theirs.item(), losses(z, y)[0] - theirs.item())
# --- 3
from story import story_scores
Z, y, words = story_scores(0)                     # the first held-out story
L = losses(Z, y)

print(Z.shape)                                    # words in the story, words the model knows
print(np.prod(softmax(Z)[np.arange(len(y)), y]))  # multiply the true words' probabilities
print(L.sum().round(2), L.mean().round(3))        # add their losses; the average per word
theirs = F.cross_entropy(torch.tensor(Z), torch.tensor(y).long(), reduction='sum')
print(abs(L.sum() - theirs.item()) < 1e-9)
