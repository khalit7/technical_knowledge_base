# Dynamic programming on the room (lesson 2). The code shown on the page; run: python3 dp_room.py
import numpy as np

# The room: cells 0..15 row by row (a1 = 0, b1 = 1, ..., d4 = 15); d4 is the goal; every move costs -1; gamma = 1.
MOVES = {"U": (-1, 0), "D": (1, 0), "L": (0, -1), "R": (0, 1)}
GOAL, GAMMA = 15, 1.0

def land(s, m):                          # the cell a move from s ends in (a wall leaves you where you are)
    r, c = divmod(s, 4); dr, dc = MOVES[m]
    return (r + dr) * 4 + c + dc if 0 <= r + dr < 4 and 0 <= c + dc < 4 else s

def model(slip):                         # P[a, s, s2]: probability that move a from s lands in s2
    P, side = np.zeros((4, 16, 16)), {"U": "LR", "D": "LR", "L": "UD", "R": "UD"}
    for a, m in enumerate(MOVES):
        for s in range(15):              # no moves out of the goal
            P[a, s, land(s, m)] += 1 - 2 * slip
            for m2 in side[m]: P[a, s, land(s, m2)] += slip
    return P

def backup(P, V):                        # Q[a, s] = reward + gamma * average of V over where a lands
    Q = -1 + GAMMA * P @ V
    Q[:, GOAL] = 0; return Q

def evaluate(P, pi, theta=1e-6):         # pi[s, a]: probability the policy picks move a in cell s
    V, k = np.zeros(16), 0
    while True:
        V_new, k = (pi.T * backup(P, V)).sum(0), k + 1     # one sweep: every cell from the old V
        if np.abs(V_new - V).max() < theta: return V_new, k
        V = V_new

def greedy(P, V):                        # the best move in each cell (ties share the probability)
    Q = backup(P, V); best = (Q >= Q.max(0) - 1e-9).T.astype(float)
    return best / best.sum(1, keepdims=True)

def policy_iteration(P, pi):
    for n in range(1, 100):
        V, _ = evaluate(P, pi, 1e-10)    # a tighter theta than the text's 0.000001: greedy below finds ties to
        new = greedy(P, V)               # within 1e-9, so the values must be that exact or ties look like wins
        if np.array_equal(new, pi): return V, pi, n
        pi = new

def value_iteration(P, theta=1e-6):
    V, k = np.zeros(16), 0
    while True:
        V_new, k = backup(P, V).max(0), k + 1
        if np.abs(V_new - V).max() < theta: return V_new, k
        V = V_new

if __name__ == "__main__":
    room, floor, uniform = model(0.0), model(0.1), np.full((16, 4), 0.25)   # uniform: the random policy
    V, k = evaluate(room, uniform)
    print(f"evaluate random policy: V(a1) = {V[0]:.2f} after {k} sweeps")
    V, pi, n = policy_iteration(room, uniform)
    print(f"policy iteration: V(a1) = {V[0]:.2f} after {n} evaluations")
    for name, P in (("room", room), ("slippery floor", floor)):
        V, k = value_iteration(P)
        print(f"value iteration, {name}: V*(a1) = {V[0]:.2f}, V*(c3) = {V[10]:.2f}, {k} sweeps")
