# Lesson 0, section 5: the value of a1 under the random policy, by averaging the returns of many walks.
# The code block on the page is this file from "import random" to the end; its output is pasted under it.
# usage: python3 average_returns.py   (Python 3.12; the standard library only)
import random

MOVES = {'U': (0, -1), 'D': (0, 1), 'L': (-1, 0), 'R': (1, 0)}   # (column, row) change; row 1 is the top

def walk(rng):
    x, y, G = 0, 0, 0                  # start in a1 (column A = 0, row 1 = 0); G adds up the rewards
    while (x, y) != (3, 3):            # until the goal, d4
        dx, dy = MOVES[rng.choice('UDLR')]       # the random policy: each move with probability 1/4
        x = min(3, max(0, x + dx))     # a move into the wall leaves the agent where it is
        y = min(3, max(0, y + dy))
        G += -1                        # every move costs -1 (gamma = 1: nothing is discounted)
    return G                           # the return of this walk

rng = random.Random(0)
total = 0
for n in range(1, 100001):
    total += walk(rng)
    if n in (1, 2, 3, 10, 1000, 100000):
        print(f'{n:>6} walks: average return {total / n:.2f}')
