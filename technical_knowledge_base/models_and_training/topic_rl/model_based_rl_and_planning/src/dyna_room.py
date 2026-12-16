# Dyna-Q on the course's slippery room (stage 2): 4 x 4, start a1, goal d4, -1 per move; a move goes the intended way
# with probability 0.8 and each perpendicular way with 0.1; a move into the outer wall stays put.
# epsilon 0.1, alpha 0.1, gamma 1, Q starts at 0, 30 episodes, 20 runs with NumPy's own random numbers
# (the page's numbers average 100 runs of the course's world engine, so they differ a little from these).
# Run: python3 dyna_room.py
import numpy as np

MOVES = [(-1, 0), (1, 0), (0, -1), (0, 1)]                  # up, down, left, right; (row, column)
SLIPS = [[2, 3], [2, 3], [0, 1], [0, 1]]                    # up and down slip left or right; left and right slip up or down
GOAL = (3, 3)                                               # d4

def step(s, a, rng):                                        # the real room (the agent never reads this function)
    u = rng.random()
    d = a if u < 0.8 else SLIPS[a][0] if u < 0.9 else SLIPS[a][1]
    r, c = s[0] + MOVES[d][0], s[1] + MOVES[d][1]
    if not (0 <= r < 4 and 0 <= c < 4): r, c = s            # the wall: stay put
    return (r, c), -1.0, (r, c) == GOAL

def run(n, episodes=30, alpha=0.1, eps=0.1, gamma=1.0, seed=0):
    rng, Q, lens = np.random.default_rng(seed), np.zeros((4, 4, 4)), []
    counts = {}                                             # the model: counts[(s, a)][s2] = times (s, a) landed in s2
    def update(s, a, r, s2, done):                          # the Q-learning update, for real and planned moves alike
        target = r if done else r + gamma * Q[s2].max()
        Q[s][a] += alpha * (target - Q[s][a])
    for _ in range(episodes):
        s, t, done = (0, 0), 0, False
        while not done:
            q = Q[s]; a = int(rng.integers(4)) if rng.random() < eps else int(rng.choice(np.flatnonzero(q == q.max())))
            s2, r, done = step(s, a, rng); t += 1           # 1. act epsilon-greedily, observe r and s2
            update(s, a, r, s2, done)                       # 2. direct update: learn from the real move
            counts.setdefault((s, a), {}); counts[(s, a)][s2] = counts[(s, a)].get(s2, 0) + 1   # 3. model update
            pairs = list(counts)
            for _ in range(n):                              # 4. planning: n moves replayed from the model
                ps, pa = pairs[rng.integers(len(pairs))]    #    a (state, move) pair tried before
                nxt = list(counts[(ps, pa)]); w = np.array([counts[(ps, pa)][x] for x in nxt], float)
                ps2 = nxt[rng.choice(len(nxt), p=w / w.sum())]   #    a landing cell drawn by its count
                update(ps, pa, -1.0, ps2, ps2 == GOAL)
            s = s2
        lens.append(t)
    return lens

for n in [0, 5, 50]:
    lens = np.array([run(n, seed=k) for k in range(20)])
    print(f"n = {n:2d}: moves per episode, episodes 1-10 in total {lens[:, :10].sum(1).mean():.0f}, "
          f"episodes 21-30 on average {lens[:, 20:].mean():.1f}")
