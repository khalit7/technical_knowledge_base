# SARSA and Q-learning on the course's cliff (stage 4): 6 x 4, start a4, goal f4, cliff b4 to e4.
# -1 per move; a step into the cliff costs -100 and sends the agent back to a4 (the episode goes on). Deterministic moves.
# epsilon 0.1, alpha 0.5, gamma 1, Q starts at 0, 500 episodes, 20 runs with NumPy's own random numbers
# (the page's numbers average 100 runs of the course's world engine, so they differ a little from these).
# Run: python3 sarsa_q_cliff.py
import numpy as np

W, H, START, GOAL = 6, 4, (3, 0), (3, 5)                    # (row, column), rows 1..4 are 0..3
CLIFF = {(3, c) for c in range(1, 5)}
MOVES = [(-1, 0), (1, 0), (0, -1), (0, 1)]                  # up, down, left, right

def step(s, a):
    r, c = s[0] + MOVES[a][0], s[1] + MOVES[a][1]
    if not (0 <= r < H and 0 <= c < W): r, c = s           # a move into the outer wall stays put
    if (r, c) in CLIFF: return START, -100.0, False
    return (r, c), -1.0, (r, c) == GOAL

def eps_greedy(Q, s, eps, rng):
    if rng.random() < eps: return int(rng.integers(4))
    q = Q[s]; best = np.flatnonzero(q == q.max())
    return int(rng.choice(best))

def run(method, episodes=500, alpha=0.5, eps=0.1, gamma=1.0, seed=0):
    rng, Q, sums = np.random.default_rng(seed), np.zeros((H, W, 4)), []
    for _ in range(episodes):
        s, a, total, done = START, eps_greedy(Q, START, eps, rng), 0.0, False
        while not done:
            s2, r, done = step(s, a); total += r
            a2 = eps_greedy(Q, s2, eps, rng)                # the move the agent will actually make next
            if done: target = r                             # nothing after the goal
            elif method == "sarsa": target = r + gamma * Q[s2][a2]       # the move it will take
            else: target = r + gamma * Q[s2].max()                      # the best move, whatever it takes
            Q[s][a] += alpha * (target - Q[s][a])
            s, a = s2, a2
        sums.append(total)
    return Q, sums

def greedy_path(Q, limit=30):
    s, path = START, ["a4"]
    for _ in range(limit):
        s, _, done = step(s, int(np.argmax(Q[s]))); path.append("abcdef"[s[1]] + str(s[0] + 1))
        if done: break
    return " ".join(path)

for method in ["sarsa", "q"]:
    rows, last100 = {}, []
    for seed in range(20):
        Q, sums = run(method, seed=seed)
        last100.append(np.mean(sums[-100:]))
        path = greedy_path(Q).split()
        row = "row " + next(c for c in path if c[0] == "d")[1] if path[-1] == "f4" else "loops"
        rows[row] = rows.get(row, 0) + 1
    print(f"{method:5s}: reward per episode, last 100, mean of 20 runs = {np.mean(last100):.1f}; "
          f"greedy path crosses column d in: {dict(sorted(rows.items()))}")
