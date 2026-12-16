"""Lesson 4's runs on the big room (stage 5 of the course's world): a network for Q, with and without the fixes.

Every network number the lesson quotes comes from this script; it writes big_room_out.json (read by the page's data part,
written by make_data.py) and prints the summary kept in big_room_output.txt. CPU only, 4 processes of 2 threads, about
5 minutes. Run from this folder (src/ of the page):

  nice -n 15 uv run --no-project --index https://download.pytorch.org/whl/cpu --index-strategy unsafe-best-match \\
      --with "torch==2.14.1+cpu" --with numpy python big_room_dqn.py | tee big_room_output.txt

The room: 20 x 20, start a1, goal t20, walls f1-f15, k6-k20, p1-p15 (cells named like a chessboard: columns a to t left
to right, rows 1 to 20 top to bottom), -1 per move, a move into a wall or the edge stays put, gamma = 1. The network sees
only the position as two numbers, (x, y) = (column / 19, row / 19). The true Q* comes from value iteration with the
course's world engine (world.py), so every learned Q can be compared with the truth.
"""
import json, os, sys, time
import multiprocessing as mp
import numpy as np
import torch
import torch.nn as nn

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'src', 'world'))
import world as W  # the course's world engine (read only)

torch.set_num_threads(2)
GAMMA = 1.0
HIDDEN = 256
STEPS = 120000


def big_room():
    # stage 5, the walls named in lowercase (the same room as the world engine's stage5() since its fix of 2026-12-16)
    walls = ['f%d' % r for r in range(1, 16)] + ['k%d' % r for r in range(6, 21)] + ['p%d' % r for r in range(1, 16)]
    return W.make_grid(20, 20, 'a1', {'t20': -1}, walls=walls, name='5. The big room')


g = big_room()
LIVE = g['live']                                   # the 354 cells where the agent can stand (goal and walls excluded)
VSTAR = np.array(W.value_iteration(g, GAMMA)['V'])  # V*(s) = minus the moves to t20
QSTAR = np.zeros((g['n'], 4))
for s in LIVE:
    for a in range(4):
        n, r, done, _ = W.result(g, s, a)
        QSTAR[s, a] = r + (0.0 if done else GAMMA * VSTAR[n])
XY = np.array([W.xy(g, s) for s in range(g['n'])], dtype=np.float32)   # (x, y) of every cell
X_LIVE = torch.tensor(XY[LIVE])
C = lambda name: W.cidx(g, name)


# --- page: the network (start)
def qnet():
    # (x, y) in, four numbers out: Q(s, up), Q(s, down), Q(s, left), Q(s, right)
    return nn.Sequential(nn.Linear(2, HIDDEN), nn.ReLU(), nn.Linear(HIDDEN, HIDDEN), nn.ReLU(), nn.Linear(HIDDEN, 4))
# --- page: the network (end)


def q_of(net, cells):
    with torch.no_grad():
        return net(torch.tensor(XY[cells])).numpy()


def greedy_walk(Q, s, cap=100):
    # follow argmax Q from s; the number of moves to the goal, or None if it has not arrived after cap moves
    for k in range(cap):
        n, r, done, _ = W.result(g, s, int(np.argmax(Q[s])))
        if done:
            return k + 1
        s = n
    return None


def measure(net):
    q = q_of(net, LIVE)
    Q = np.zeros((g['n'], 4)); Q[LIVE] = q
    err = q - QSTAR[LIVE]
    return {'rms': float(np.sqrt(np.mean(err ** 2))),          # RMS of Q - Q* over 354 cells x 4 moves
            'maxabs': float(np.max(np.abs(q))),                # the largest |Q| the network outputs
            'bias': float(np.mean(q.max(1) - VSTAR[LIVE])),    # mean of max_a Q(s, a) - V*(s): above 0 = overestimates
            'reach': float(np.mean([greedy_walk(Q, s) is not None for s in LIVE])),  # share of cells whose greedy walk reaches t20
            'a1': greedy_walk(Q, g['start'], 200)}             # moves from a1 by the greedy policy (60 is the fewest)


SNAP = [2000, 5000, 10000, 20000, 40000, 80000, 120000]   # max_a Q of every cell, for the maps
PROBES = [20500, 40500, 60500, 100500]                     # online and target Q at a few cells, 500 updates after a copy
PROBE = ['a1', 'a2', 'b1', 'e1', 'e16']


def run(args):
    """One training run. buffer: how many recent transitions the minibatch is drawn from (32: no replay, the batch is
    the last 32 moves; 10,000: experience replay). C: copy the online network into the target network every C updates
    (C = 1: no target network, the target comes from the network being trained). double: Double DQN's target.
    Every episode starts in a random free cell and ends at t20, or is cut after 100 moves (then a new one starts)."""
    name, buffer, Cp, double, seed = args
    eps, batch, lr, warmup, cap = 0.1, 32, 5e-4, 1000, 100
    torch.set_num_threads(2)
    rng = np.random.default_rng(seed); torch.manual_seed(seed)
    net = qnet(); tgt = qnet(); tgt.load_state_dict(net.state_dict())
    opt = torch.optim.Adam(net.parameters(), lr=lr)
    S = np.zeros(buffer, np.int64); A = np.zeros(buffer, np.int64); R = np.zeros(buffer, np.float32)
    S2 = np.zeros(buffer, np.int64); D = np.zeros(buffer, np.float32); size = 0; ptr = 0
    s = LIVE[rng.integers(len(LIVE))]; t = 0; log = []; snaps = {}; probes = {}; updates = 0; state = None; batch_cells = None
    for step in range(1, STEPS + 1):
        # act: epsilon-greedy on the online network
        if rng.random() < eps:
            a = int(rng.integers(4))
        else:
            with torch.no_grad():
                a = int(net(torch.tensor(XY[s:s + 1])).argmax())
        n, r, done, _ = W.result(g, s, a)
        # store the transition (the oldest is overwritten when the buffer is full)
        S[ptr], A[ptr], R[ptr], S2[ptr], D[ptr] = s, a, r, n, float(done)
        ptr = (ptr + 1) % buffer; size = min(size + 1, buffer)
        s = n; t += 1
        if done or t >= cap:
            s = LIVE[rng.integers(len(LIVE))]; t = 0
        if step > warmup:
            # --- page: one update (start)
            if buffer <= batch:
                idx = np.arange(size)                          # no replay: the last 32 moves, in order
            else:
                idx = rng.integers(size, size=batch)           # replay: 32 moves drawn at random from the buffer
            xs, xn = torch.tensor(XY[S[idx]]), torch.tensor(XY[S2[idx]])
            with torch.no_grad():                              # the target is a label: no gradient flows into it
                if double:
                    best = net(xn).argmax(1, keepdim=True)     # Double DQN: the online network picks the next move
                    qn = tgt(xn).gather(1, best).squeeze(1)    # ... and the target network scores it
                elif Cp > 1:
                    qn = tgt(xn).max(1).values                 # DQN: the frozen copy gives max_a' Q(s', a')
                else:
                    qn = net(xn).max(1).values                 # no target network: the network being trained
                y = torch.tensor(R[idx]) + GAMMA * (1 - torch.tensor(D[idx])) * qn
            q = net(xs).gather(1, torch.tensor(A[idx]).unsqueeze(1)).squeeze(1)
            loss = ((y - q) ** 2).mean()
            opt.zero_grad(); loss.backward(); opt.step(); updates += 1
            if Cp > 1 and updates % Cp == 0:
                tgt.load_state_dict(net.state_dict())          # refresh the frozen copy every Cp updates
            # --- page: one update (end)
        if step % 1000 == 0:
            m = measure(net); m['step'] = step; log.append(m)
        if seed == 1 and step == 20000 and step > warmup and name in ('naive', 'dqn'):
            batch_cells = [W.cname(g, int(c)) for c in S[idx]]   # the cells of one minibatch, for section 4's figure
        if (name, seed) == ('dqn', 1) and step == 20000:
            state = {k: v.clone() for k, v in net.state_dict().items()}   # for chase(): a network part-way through training
        if step in SNAP:
            snaps[step] = [round(float(v), 2) for v in q_of(net, LIVE).max(1)]
        if step in PROBES:
            probes[step] = {'online': {c: [round(float(v), 2) for v in q_of(net, [C(c)])[0]] for c in PROBE},
                            'target': {c: [round(float(v), 2) for v in q_of(tgt, [C(c)])[0]] for c in PROBE}}
    return {'name': name, 'seed': seed, 'log': log, 'snaps': snaps, 'probes': probes,
            'state': state, 'batch_cells': batch_cells}


def supervised(seed=0, frac=0.3, steps=3000):
    """Section 1: fit V* by plain regression from the (x, y) of 30% of the cells, then ask about the other 70%."""
    rng = np.random.default_rng(seed); torch.manual_seed(seed)
    cells = np.array(LIVE); seen = rng.choice(len(cells), int(round(frac * len(cells))), replace=False)
    mask = np.zeros(len(cells), bool); mask[seen] = True
    net = nn.Sequential(nn.Linear(2, HIDDEN), nn.ReLU(), nn.Linear(HIDDEN, HIDDEN), nn.ReLU(), nn.Linear(HIDDEN, 1))
    opt = torch.optim.Adam(net.parameters(), lr=1e-3)
    x = torch.tensor(XY[cells[mask]]); y = torch.tensor(VSTAR[cells[mask]], dtype=torch.float32)
    for _ in range(steps):
        loss = ((net(x).squeeze(1) - y) ** 2).mean(); opt.zero_grad(); loss.backward(); opt.step()
    with torch.no_grad():
        v = net(X_LIVE).squeeze(1).numpy()
    e = v - VSTAR[LIVE]
    # a cell "beside a wall": its left or right neighbour is an inner wall cell, so the value jumps across it
    side = np.array([any(0 <= (s % 20) + dc < 20 and (s + dc) in g['walls'] for dc in (-1, 1)) for s in LIVE])
    return {'seen': int(mask.sum()), 'unseen': int((~mask).sum()),
            'rms_seen': float(np.sqrt(np.mean(e[mask] ** 2))), 'rms_unseen': float(np.sqrt(np.mean(e[~mask] ** 2))),
            'rms_unseen_wall': float(np.sqrt(np.mean(e[~mask & side] ** 2))), 'rms_unseen_open': float(np.sqrt(np.mean(e[~mask & ~side] ** 2))),
            'n_unseen_wall': int((~mask & side).sum()),
            'seen_cells': [W.cname(g, int(c)) for c in cells[mask]],
            'V_net': [round(float(x), 2) for x in v]}


def chase(state, cell='a1', act=1, nxt='a2', lr=0.0005, k=10, frozen=False):
    """Section 2: the label moves. The DQN network of seed 1 after 20,000 steps (part-way through training); repeat one
    plain gradient step on one transition (a1, down, -1, a2), the target computed each time from the same network."""
    net = qnet(); net.load_state_dict(state)
    tgt = qnet(); tgt.load_state_dict(state)          # frozen=True: the label comes from this copy, which never changes
    xs = torch.tensor(XY[[C(cell)]]); xn = torch.tensor(XY[[C(nxt)]])
    rows = []
    opt = torch.optim.SGD(net.parameters(), lr=lr)
    for i in range(k + 1):
        with torch.no_grad():
            qn = (tgt if frozen else net)(xn)[0]; y = -1.0 + float(qn.max())
        q = net(xs)[0, act]
        rows.append({'update': i, 'Q': round(q.item(), 3), 'y': round(y, 3), 'Qnext': [round(float(v), 3) for v in qn]})
        if i == k:
            break
        loss = (y - q) ** 2; opt.zero_grad(); loss.backward(); opt.step()
    return rows


def triad_toy(w0=10.0, alpha=0.1, gamma=1.0, k=10):
    """Section 3: Sutton and Barto's w, 2w pair (section 11.2). Two states, one weight; the first is worth w, the second 2w;
    the update is TD(0) on the one transition first -> second (reward 0), never on the second state's own move."""
    w = w0; ws = [w]
    for _ in range(k):
        delta = 0 + gamma * 2 * w - w        # TD error: reward + gamma * value next - value now
        w = w + alpha * delta * 1            # semi-gradient step; the first state's feature is 1
        ws.append(w)
    return ws


if __name__ == '__main__':
    T0 = time.time()
    out = {'room': {'cells': len(LIVE), 'V_a1': float(VSTAR[g['start']]), 'V_star': [float(VSTAR[s]) for s in LIVE],
                    'cells_names': [W.cname(g, s) for s in LIVE], 'walls': sorted(W.cname(g, s) for s in g['walls'])}}
    print('big room: %d free cells, V*(a1) = %g, Q*(a1) = %s' % (len(LIVE), VSTAR[g['start']], QSTAR[g['start']].tolist()))
    out['triad'] = {'w': triad_toy(), 'w_onpolicy_note': 'see lesson_numbers.py'}
    print('w, 2w toy (alpha 0.1, gamma 1, w0 10):', ' '.join('%.4g' % w for w in out['triad']['w']))
    sv = supervised(); out['supervised'] = sv
    print('supervised fit of V* on %d of %d cells: RMS error on them %.2f, on the %d unseen %.2f (beside a wall %.2f over %d cells, elsewhere %.2f)'
          % (sv['seen'], len(LIVE), sv['rms_seen'], sv['unseen'], sv['rms_unseen'], sv['rms_unseen_wall'], sv['n_unseen_wall'], sv['rms_unseen_open']))
    CONF = [('naive', 32, 1, False), ('replay', 10000, 1, False), ('target', 32, 1000, False),
            ('dqn', 10000, 1000, False), ('double', 10000, 1000, True)]
    SEEDS = [1, 2, 3]
    jobs = [(n, b, c, d, sd) for (n, b, c, d) in CONF for sd in SEEDS]
    with mp.get_context('spawn').Pool(4) as pool:   # spawn: a forked child inherits torch's thread pool and hangs
        res = pool.map(run, jobs)
    out['runs'] = {n: [] for (n, *_r) in CONF}
    for r in res:
        last = r['log'][-1]; worst = max(m['maxabs'] for m in r['log'])
        print('%-7s seed %d: final RMS %.2f  max|Q| final %.1f, largest seen %.1f  bias %+.2f  reach %.0f%%  a1 %s'
              % (r['name'], r['seed'], last['rms'], last['maxabs'], worst, last['bias'], 100 * last['reach'], last['a1']))
        out['runs'][r['name']].append({'seed': r['seed'], 'log': r['log'], 'snaps': r['snaps'], 'probes': r['probes']})
        if r['batch_cells']:
            out['batch_' + r['name']] = r['batch_cells']
        if r['state'] is not None:
            out['chase'] = chase(r['state']); out['chase_frozen'] = chase(r['state'], frozen=True)
    print('the label moves (DQN network of seed 1 after 20,000 steps, one plain gradient step of size 0.0005 at a time on (a1, down, -1, a2)):')
    for row in out['chase']:
        print('  after %2d updates: Q(a1, down) %.3f  target y %.3f' % (row['update'], row['Q'], row['y']))
    print('the same with the label from a frozen copy:')
    for row in out['chase_frozen']:
        print('  after %2d updates: Q(a1, down) %.3f  target y %.3f' % (row['update'], row['Q'], row['y']))
    out['config'] = {'steps': STEPS, 'eps': 0.1, 'batch': 32, 'lr': 5e-4, 'optimiser': 'Adam', 'warmup': 1000, 'cap': 100,
                     'replay': 10000, 'no_replay': 32, 'C': 1000, 'hidden': HIDDEN, 'seeds': SEEDS, 'gamma': GAMMA,
                     'torch': torch.__version__, 'numpy': np.__version__}
    json.dump(out, open(os.path.join(HERE, 'big_room_out.json'), 'w'), separators=(',', ':'))
    print('total %.0f s' % (time.time() - T0))
