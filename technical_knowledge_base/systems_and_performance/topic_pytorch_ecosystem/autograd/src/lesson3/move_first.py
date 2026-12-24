"""The two lines with "cuda" of section 5, and the wrong order. The same lines ran on one RTX 5090, torch 2.16.0+cu132, on 2026-12-24:
the copy was no leaf, the table that was moved first and marked last was a leaf and got its .grad. usage, with a graphics card: python -B lesson3/move_first.py"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)) + '/code')
from hand import new_table
early = new_table(); early.requires_grad = True; copy = early.to("cuda")       # marked first: the copy is a result
table = new_table().to("cuda"); table.requires_grad = True                     # moved first, marked last
copy.sum().backward(); table.sum().backward()
print(copy.is_leaf, table.is_leaf, table.grad is None)
