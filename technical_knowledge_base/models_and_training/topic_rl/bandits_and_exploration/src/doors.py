import math
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../src/world'))
from world import Rng, hs, gauss   # the course world's random numbers, so the runs match the page

means = [0.4, 1.0, 0.7]            # true values q(a) of doors 1, 2, 3: hidden from the agent

def update(old, target, alpha):    # the update every later lesson reuses
    return old + alpha * (target - old)

def run(rule, seed_run, steps=1000, eps=0.1, c=2.0):
    noise, choose = Rng(hs(1, 1, seed_run)), Rng(hs(1, 2, seed_run))
    Q, N = [0.0] * 3, [0] * 3       # estimates and counts
    for t in range(1, steps + 1):
        z = gauss(noise)            # this step's luck: payout = q(door) + z
        if rule == 'ucb' and 0 in N:                       # UCB: open every door once first
            untried = [a for a in range(3) if N[a] == 0]
            a = untried[int(choose() * len(untried))]
        elif rule == 'eps' and choose() < eps:              # epsilon-greedy: a random door
            a = int(choose() * 3)
        else:                                               # the best score; ties at random
            score = [Q[b] + (c * math.sqrt(math.log(t) / N[b]) if rule == 'ucb' else 0) for b in range(3)]
            best = [b for b in range(3) if score[b] == max(score)]
            a = best[int(choose() * len(best))] if len(best) > 1 else best[0]
        N[a] += 1
        Q[a] = update(Q[a], means[a] + z, 1 / N[a])         # alpha = 1/N: the running average
    regret = sum(N[a] * (max(means) - means[a]) for a in range(3))
    return N, [round(q, 2) for q in Q], round(regret, 1)

print('greedy  run 18:', run('greedy', 18))
print('eps 0.1 run 7: ', run('eps', 7))
print('UCB c=2 run 18:', run('ucb', 18))
