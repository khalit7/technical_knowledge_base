# Monte Carlo and TD(0) prediction on the five walks of lesson 3 (the course's stage 3: the slippery floor, model hidden).
# The walks are the cells the agent passed through (numbers.json, stage3.episodes); every move pays -1; gamma = 1; alpha = 0.1.
# Run: python3 mc_td_room.py  (prints what the lesson's "Show the code" block shows)
import numpy as np

walks = ["a1 b1 c1 d1 d2 d3 d4", "a1 b1 b1 c1 d1 d2 d3 d4", "a1 b1 c1 d1 d2 d2 d3 d4",
         "a1 b1 c1 d1 d1 d1 d2 d3 d4", "a1 b1 c1 d1 c1 d1 d1 d2 d3 d4"]
cells = [c + r for r in "1234" for c in "abcd"]           # a1 .. d4, row by row
idx = {c: i for i, c in enumerate(cells)}
alpha, gamma, GOAL = 0.1, 1.0, idx["d4"]

V_mc, V_td = np.zeros(16), np.zeros(16)                    # V(d4) stays 0: nothing is left to pay there
for walk in walks:
    s = [idx[c] for c in walk.split()]
    r = [-1.0] * (len(s) - 1)                              # r[t] is the reward of the move from s[t] to s[t+1]
    # TD(0): after every move, nudge the cell just left towards (reward + gamma * value of where you landed)
    for t in range(len(r)):
        target = r[t] + gamma * V_td[s[t + 1]]
        V_td[s[t]] += alpha * (target - V_td[s[t]])
    # Monte Carlo: only at the end, nudge every visited cell towards the return that followed it (every visit)
    G = 0.0
    returns = []
    for t in reversed(range(len(r))):
        G = r[t] + gamma * G
        returns.append((s[t], G))
    for cell, G in reversed(returns):                       # apply in time order, as the page does
        V_mc[cell] += alpha * (G - V_mc[cell])
    print(f"after walk {walks.index(walk) + 1}: MC V(a1) = {V_mc[idx['a1']]:.2f}, TD V(a1) = {V_td[idx['a1']]:.2f}")

for name in ["a1", "b1", "c1", "d1", "d2", "d3"]:
    print(f"{name}: MC {V_mc[idx[name]]:6.2f}   TD {V_td[idx[name]]:6.2f}")
