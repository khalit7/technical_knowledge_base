"""One DQN iteration in PyTorch, value by value (lesson 4, section 6): move 20,000 of the big-room run with seed 1.
Needs torch and numpy (CPU, about 15 s); run with any Python that has them, from this folder:
    python dqn_walk.py        writes dqn_walk.json (make_data.py puts it in the page) and prints the lines the page quotes
The loop between the two marks is plain DQN, the code the page shows (lines ending in "#!" only record values and are not
shown). It draws its random numbers in the order big_room_dqn.py does, so it is the same run: the asserts below compare it
with big_room_out.json (section 4's minibatch, section 2's network). Nothing in big_room_dqn.py or its output is changed.
"""
import copy, json, os
import numpy as np
import torch
import big_room_dqn as B

W, g = B.W, B.g; HERE = os.path.dirname(os.path.abspath(__file__)); LAST = 20000
torch.set_num_threads(2)
rng = np.random.default_rng(1); torch.manual_seed(1)
XY = torch.tensor(B.XY); qnet = B.qnet; rec = {}
new_start = lambda: B.LIVE[rng.integers(len(B.LIVE))]


def room(s, a):
    n, r, done, _ = W.result(g, s, a)
    return n, r, float(done)


def q_all(net, cells):
    with torch.no_grad():
        return net(XY[torch.as_tensor(cells)])


def average_alone(state, opt_state, x):
    """How the outputs at x would change if Adam stepped with this batch's gradient set to 0: only the running average of
    the earlier batches moves the weights."""
    z = qnet(); z.load_state_dict(state); oz = torch.optim.Adam(z.parameters(), lr=0.0005); oz.load_state_dict(copy.deepcopy(opt_state))
    with torch.no_grad():
        q_before = z(x)
        for v in z.parameters():
            v.grad = torch.zeros_like(v)
    oz.step()
    with torch.no_grad():
        return z(x) - q_before


pushes = []
# ---- the page's code
net, tgt = qnet(), qnet()                     # the online network and the target network
tgt.load_state_dict(net.state_dict())         # start equal
opt = torch.optim.Adam(net.parameters(), lr=0.0005)

S, A, S2 = (torch.zeros(10000, dtype=torch.long) for _ in range(3))
R, D     = torch.zeros(10000), torch.zeros(10000)   # the buffer: five columns

s, t = new_start(), 0
for step in range(1, 20001):
    # act: a random move with probability 0.1, else the largest Q
    explore = rng.random() < 0.1
    if explore:
        a = int(rng.integers(4))
    else:
        with torch.no_grad():
            a = int(net(XY[s]).argmax())
    s2, r, done = room(s, a)

    # store: one row, over the oldest when the buffer is full
    k = (step - 1) % 10000
    if step == LAST: rec.update(s=s, a=a, r=r, s2=s2, done=done, explore=bool(explore), slot=k, t=t, qs=q_all(net, [s])[0].tolist(), old=[int(S[k]), int(A[k]), int(S2[k])])  #!
    S[k], A[k], R[k], S2[k], D[k] = s, a, r, s2, done
    s, t = s2, t + 1
    if done or t == 100:
        s, t = new_start(), 0
    if step <= 1000:                          # first fill the buffer a little
        continue

    # sample: 32 rows
    i = torch.tensor(rng.integers(min(step, 10000), size=32))
    # label: from the frozen copy, no gradient
    with torch.no_grad():
        y = R[i] + (1 - D[i]) * tgt(XY[S2[i]]).max(1).values
    # learn: one step on the online network
    q    = net(XY[S[i]])[torch.arange(32), A[i]]
    loss = ((y - q) ** 2).mean()
    if step == LAST: before = {n_: {k_: v.clone() for k_, v in m.state_dict().items()} for n_, m in (('net', net), ('tgt', tgt))}  #!
    if step == LAST: before['opt'] = copy.deepcopy(opt.state_dict())  #!
    if step > LAST - 1000: pushes.append(float(average_alone(net.state_dict(), opt.state_dict(), XY[[B.C('n14')]])[0, 3]))  #!
    opt.zero_grad(); loss.backward(); opt.step()
    # copy: every 1,000 updates
    if step % 1000 == 0:
        tgt.load_state_dict(net.state_dict())
# ---- end of the page's code

old = {n: qnet() for n in ('net', 'tgt')}
for n in old:
    old[n].load_state_dict(before[n])
O = json.load(open(os.path.join(HERE, 'big_room_out.json'))); nm = lambda c: W.cname(g, int(c)); MV = ['up', 'down', 'left', 'right']
assert [nm(c) for c in S[i]] == O['batch_dqn'], 'not section 4\'s minibatch'
c0 = O['chase'][0]; a12 = q_all(net, [B.C('a1'), B.C('a2')])
assert abs(float(a12[0, 1]) - c0['Q']) < 2e-3 and abs(float(a12[1].max()) - 1 - c0['y']) < 2e-3, 'not section 2\'s network'

r4 = lambda x: [round(float(v), 4) for v in x]
with torch.no_grad():
    ot, nt = old['tgt'](XY[S2[i]]), tgt(XY[S2[i]]); on = old['net'](XY[S2[i]])
    q1 = net(XY[S[i]])[torch.arange(32), A[i]]
    y_next = R[i] + (1 - D[i]) * nt.max(1).values                       # the labels the same rows would get after the copy
    y_dbl = R[i] + (1 - D[i]) * ot.gather(1, on.argmax(1, keepdim=True)).squeeze(1)   # Double DQN's label for the same rows
p = qnet(); p.load_state_dict(before['net']); so = torch.optim.SGD(p.parameters(), lr=0.0005)          # the same batch, one plain gradient step instead of Adam's
lp = ((y - p(XY[S[i]])[torch.arange(32), A[i]]) ** 2).mean(); so.zero_grad(); lp.backward(); so.step()
with torch.no_grad():
    loss_plain = float(((y - p(XY[S[i]])[torch.arange(32), A[i]]) ** 2).mean())
coast = average_alone(before['net'], before['opt'], XY[S[i]])[torch.arange(32), A[i]]
q0, err = q.detach(), (y - q).detach()
true = [float(B.QSTAR[int(S[j]), int(A[j])]) for j in i]
out = {'step': LAST, 'updates': LAST - 1000,
       'move': {'s': nm(rec['s']), 'a': MV[rec['a']], 'r': rec['r'], 's2': nm(rec['s2']), 'done': int(rec['done']), 'explore': rec['explore'], 'slot': rec['slot'],
                'q': r4(rec['qs']), 'old': [nm(rec['old'][0]), MV[rec['old'][1]], nm(rec['old'][2])], 'steps_into_walk': rec['t']},
       'age': [int((LAST - 1 - int(j)) % 10000) for j in i],            # how many moves ago each row was stored (0 = the move just made)
       's': [nm(S[j]) for j in i], 'a': [MV[int(A[j])] for j in i], 'r': [float(R[j]) for j in i], 's2': [nm(S2[j]) for j in i], 'done': [int(D[j]) for j in i],
       'next_q': [r4(v) for v in ot], 'max': r4(ot.max(1).values), 'y': r4(y), 'q': r4(q0), 'err': r4(err), 'sq': r4(err ** 2), 'q1': r4(q1),
       'loss': round(float(loss.detach()), 4), 'loss1': round(float(((y - q1) ** 2).mean()), 4), 'coast': r4(coast), 'push_down': sum(p < 0 for p in pushes), 'push_n': len(pushes), 'push_last': r4(pushes[-6:]), 'loss_plain': round(loss_plain, 4), 'y_next': r4(y_next), 'y_double': r4(y_dbl), 'online_next_q': [r4(v) for v in on], 'true': true}
json.dump(out, open(os.path.join(HERE, 'dqn_walk.json'), 'w'), indent=1)
if __name__ == '__main__':
    print('move', out['move'])
    print('loss %.4f -> %.4f on the same rows (one plain gradient step instead: %.4f)' % (out['loss'], out['loss1'], out['loss_plain']))
    d = [b - a for a, b in zip(out['q'], out['q1'])]; print('with this batch\'s gradient set to 0: %.4f to %.4f, row 19 %.4f' % (min(out['coast']), max(out['coast']), out['coast'][18])); print('row 19 %.4f' % d[18]); print('the average alone pushes Q(n14, right) down in %d of the last %d updates; the last six: %s' % (out['push_down'], out['push_n'], out['push_last'])); print('change of the 32 predictions: %.4f to %.4f' % (min(d), max(d)))
    for j in range(32):
        print('%2d %4s %-5s %3d %4s d%d age %5d | max %7.2f y %7.2f | q %7.2f err %+6.2f sq %6.3f | q1 %7.2f | next y %7.2f dbl %7.2f true %4d' % (
            j + 1, out['s'][j], out['a'][j], out['r'][j], out['s2'][j], out['done'][j], out['age'][j], out['max'][j], out['y'][j], out['q'][j], out['err'][j], out['sq'][j],
            out['q1'][j], out['y_next'][j], out['y_double'][j], out['true'][j]))
