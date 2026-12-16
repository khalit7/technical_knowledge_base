#!/usr/bin/env python3
"""Lesson 8's numbers (the Reading tab): the route-as-tokens bridge of the course's world, and the real GSM8K rollouts.

Run from this folder: python3 l8_numbers.py   (numpy; about 1 minute). Writes l8_numbers.json, which make_l8_data.py turns
into parts/40_js_l8_0data.js, and check_l8.py compares with the prose.

What it computes
- the bridge (../../src/world/world.py): the toy policy's chance of success, exactly (dynamic programming over cell and tokens used),
  the probability of the shortest route, how often a group of K answers all score the same;
- one GRPO step by hand at the empty prefix for the world's fixed group of 4 routes;
- GRPO training runs on the bridge: a policy with its own 5 logits at every prefix (a table, so nothing generalises), started from
  the toy policy; one group of K = 8 routes per step, one gradient step per group (so the ratio is 1 and PPO's clip never binds);
  advantages (r - mean) / std over the group (population std), each answer's token terms summed (no division by length), averaged over the group;
  learning rate 1.0; 200 steps; 20 seeded runs. The chance of success is computed exactly after every step.
  Run with the correct checker (reward 1 if the walk ends on d4) and with a lenient one (reward 1 if the walk passes through d4 anywhere).
- the per-token KL penalty on the shortest route between a trained policy (run 0 after 60 steps) and the starting (toy) policy;
- from the real rollouts (inputs/rollouts_extract.json, written by rollouts/mk_data.py): GSM8K problem 3's group of 16, its GRPO advantages,
  the reward model's scores of answer 1 (correct) and answer 7 (wrong) with the Bradley-Terry probability, the reward model's
  pairwise accuracy (AUC) over all 160 answers, uniform groups, the three checkers' pass counts.
"""
import json
import math
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent.parent / 'src' / 'world'))
import world  # noqa: E402

TOK = ['U', 'D', 'L', 'R', 'END']
TOY = [0.1, 0.3, 0.1, 0.3, 0.2]
CAP = 10
G1 = world.stage1()
D4 = world.cidx(G1, 'd4')
START = G1['start'] if isinstance(G1, dict) else G1.start


def mv(s, a):
    return world.move(G1, s, a)


# ---- exact success under the toy policy (a prefix-independent policy) from (cell, tokens used, visited d4 yet) ----
def default_value(p, lenient=False):
    """f[(cell, t, seen)] = P(reward 1) from a prefix of t tokens ending (so far) in cell, acting with p from here on."""
    memo = {}

    def f(s, t, seen):
        key = (s, t, seen)
        if key in memo:
            return memo[key]
        seen = seen or s == D4
        if t == CAP:
            v = 1.0 if (seen if lenient else s == D4) else 0.0
        else:
            v = p[4] * (1.0 if (seen if lenient else s == D4) else 0.0)
            for a in range(4):
                v += p[a] * f(mv(s, a), t + 1, seen)
        memo[key] = v
        return v
    return f


def softmax(z):
    z = np.asarray(z, float)
    e = np.exp(z - z.max())
    return e / e.sum()


class TablePolicy:
    """Its own 5 logits at every prefix it has met; the toy logits elsewhere."""

    def __init__(self):
        self.z0 = np.log(np.array(TOY))
        self.table = {}

    def logits(self, pre):
        return self.table.get(pre, self.z0)

    def probs(self, pre):
        return softmax(self.logits(pre))


def sample(pol, rng):
    toks, pre = [], ()
    while len(toks) < CAP:
        k = rng.choice(5, p=pol.probs(pre))
        toks.append(k)
        pre = pre + (k,)
        if k == 4:
            break
    return toks


def walk(toks):
    s, cells = START, [START]
    for k in toks:
        if k == 4:
            break
        s = mv(s, k)
        cells.append(s)
    return cells


def reward(toks, lenient=False):
    cells = walk(toks)
    return 1.0 if ((D4 in cells) if lenient else cells[-1] == D4) else 0.0


def exact_success(pol, lenient=False):
    f = default_value(TOY, lenient)

    def rec(pre, s, seen):
        seen = seen or s == D4
        if pre not in pol.table:
            return f(s, len(pre), seen)
        if len(pre) == CAP:
            return 1.0 if (seen if lenient else s == D4) else 0.0
        p = pol.probs(pre)
        v = p[4] * (1.0 if (seen if lenient else s == D4) else 0.0)
        for a in range(4):
            v += p[a] * rec(pre + (a,), mv(s, a), seen)
        return v
    return rec((), START, False)


def mean_length(pol):
    """Average number of tokens written (END counted), exactly."""
    memo = {}

    def dflt(t):
        if t in memo:
            return memo[t]
        if t == CAP:
            return 0.0
        p = TOY
        v = 1.0 + sum(p[a] * dflt(t + 1) for a in range(4))
        memo[t] = v
        return v

    def rec(pre):
        if pre not in pol.table:
            return dflt(len(pre))
        if len(pre) == CAP:
            return 0.0
        p = pol.probs(pre)
        return 1.0 + sum(p[a] * rec(pre + (a,)) for a in range(4))
    return rec(())


def grpo_step(pol, group, adv, lr):
    """Gradient ascent on (1/K) sum_i A_i sum_t log pi(token_t | prefix_t): for a softmax, d log p_k / d z = onehot(k) - p."""
    K = len(group)
    grads = {}
    for toks, A in zip(group, adv):
        if A == 0:
            continue
        pre = ()
        for k in toks:
            p = pol.probs(pre)
            g = -p * A
            g[k] += A
            grads[pre] = grads.get(pre, 0) + g / K
            pre = pre + (k,)
    for pre, g in grads.items():
        pol.table[pre] = pol.logits(pre) + lr * g


def group_adv(r):
    r = np.asarray(r, float)
    m, sd = r.mean(), r.std()
    return m, sd, (np.zeros_like(r) if sd == 0 else (r - m) / sd)


def run(seed, steps=200, K=8, lr=1.0, lenient=False, snapshot=None):
    rng = np.random.default_rng(seed)
    pol = TablePolicy()
    succ, lsucc, uniform, length = [exact_success(pol)], [exact_success(pol, True)], [], [mean_length(pol)]
    snap = None
    for step in range(1, steps + 1):
        group = [sample(pol, rng) for _ in range(K)]
        r = [reward(t, lenient) for t in group]
        m, sd, A = group_adv(r)
        uniform.append(1 if sd == 0 else 0)
        grpo_step(pol, group, A, lr)
        succ.append(exact_success(pol))
        lsucc.append(exact_success(pol, True))
        length.append(mean_length(pol))
        if snapshot and step == snapshot:
            snap = {k: v.copy() for k, v in pol.table.items()}
    return dict(succ=succ, lsucc=lsucc, uniform=uniform, length=length, snap=snap)


def mean_se(rows):
    a = np.array(rows, float)
    return a.mean(0), a.std(0, ddof=1) / math.sqrt(a.shape[0])


def main():
    out = {}
    f = default_value(TOY)
    p_succ = f(START, 0, False)
    out['toy_success'] = p_succ
    out['toy_success_world'] = world.route_success(world.route_policy(TOY))
    shortest = [3, 3, 3, 1, 1, 1, 4]
    out['shortest_prob'] = float(np.prod([TOY[k] for k in shortest]))
    out['shortest_logprob'] = float(sum(math.log(TOY[k]) for k in shortest))
    out['prefixes_unfinished'] = sum(4 ** i for i in range(CAP))
    for K in (4, 8, 16):
        out[f'p_all_fail_K{K}'] = (1 - p_succ) ** K
        out[f'p_all_pass_K{K}'] = p_succ ** K
    # the world's fixed group of 4 and one GRPO step at the empty prefix
    routes = ['R END', 'D D END', 'R U R R L D D R R D', 'L U D L D D L D END']
    grp = [[TOK.index(x) for x in r.split()] for r in routes]
    rw = [reward(t) for t in grp]
    m, sd, A = group_adv(rw)
    out['group'] = dict(routes=routes, rewards=rw, mean=m, std=sd, adv=list(A), lengths=[len(t) for t in grp],
                        cells=[[world.cname(G1, s) for s in walk(t)] for t in grp])
    first = np.zeros(5)
    for t, a in zip(grp, A):
        first[t[0]] += a
    p0 = np.array(TOY)
    grad_sum = first - p0 * A.sum()           # sum over the group of A_i (onehot - p); A sums to 0, so the p term vanishes
    out['first_token_grad_sum'] = list(grad_sum)
    out['first_token_grad_mean'] = list(grad_sum / 4)
    lr = 1.0
    z1 = np.log(p0) + lr * grad_sum / 4
    out['first_token_after'] = list(softmax(z1))
    out['first_token_lr'] = lr
    # also the same with plain REINFORCE weights (no baseline): only the winner counts
    g_rf = np.zeros(5)
    for t, r in zip(grp, rw):
        oh = np.zeros(5)
        oh[t[0]] = 1
        g_rf += r * (oh - p0)
    out['first_token_grad_reinforce_sum'] = list(g_rf)
    # one full GRPO step on the world's group, from the toy policy: success before and after
    pol = TablePolicy()
    grpo_step(pol, grp, A, lr)
    out['one_step_success_after'] = exact_success(pol)
    out['one_step_first_probs'] = list(pol.probs(()))

    # training runs
    S, steps = 20, 200
    runs = [run(s, steps=steps, snapshot=60) for s in range(S)]
    lruns = [run(100 + s, steps=steps, lenient=True) for s in range(S)]
    ms, se = mean_se([r['succ'] for r in runs])
    mu = np.array([r['uniform'] for r in runs], float).mean(0)
    ml, _ = mean_se([r['length'] for r in runs])
    out['train'] = dict(runs=S, steps=steps, K=8, lr=1.0, succ_mean=list(ms), succ_se=list(se), uniform_frac=list(mu),
                        length_mean=list(ml))
    # uniform groups in blocks of 20 steps
    blocks = [float(mu[i:i + 20].mean()) for i in range(0, steps, 20)]
    out['train']['uniform_blocks20'] = blocks
    allfail = np.array([[1 if (u and r['succ'][i] < 0.5) else 0 for i, u in enumerate(r['uniform'])] for r in runs], float)
    out['train']['uniform_allfail_first20'] = float(allfail[:, :20].mean())
    lm, lse = mean_se([r['succ'] for r in lruns])
    ll, lls = mean_se([r['lsucc'] for r in lruns])
    out['lenient'] = dict(runs=S, true_mean=list(lm), true_se=list(lse), lenient_mean=list(ll), lenient_se=list(lls))
    for key, idx in (('s0', 0), ('s20', 20), ('s50', 50), ('s100', 100), ('s200', 200)):
        out['train'][key] = [float(ms[idx]), float(se[idx])]
        out['lenient'][key] = dict(true=[float(lm[idx]), float(lse[idx])], lenient=[float(ll[idx]), float(lls[idx])])
    # KL penalty on the route the trained policy most likes: run 0 after 60 steps (its greedy route: the most likely token at every prefix),
    # against the starting (toy) policy, the reference; beta = 0.1 is this page's choice (a published value is far smaller per token, but
    # the bridge's answers are 10 tokens long, not hundreds)
    snap = runs[0]['snap']
    trained = TablePolicy()
    trained.table = snap
    beta = 0.1
    pre, gtoks = (), []
    while len(gtoks) < CAP:
        k = int(np.argmax(trained.probs(pre)))
        gtoks.append(k)
        pre = pre + (k,)
        if k == 4:
            break
    pre, rows = (), []
    for k in gtoks:
        p, q = float(trained.probs(pre)[k]), TOY[k]
        lr_ = math.log(p / q)
        rows.append(dict(token=TOK[k], p=p, p_ref=q, logratio=lr_, penalty=-beta * lr_))
        pre = pre + (k,)
    rw_g = reward(gtoks)
    out['kl_route'] = dict(beta=beta, step=60, run=0, tokens=[TOK[k] for k in gtoks], cells=[world.cname(G1, s) for s in walk(gtoks)],
                           reward=rw_g, rows=rows, sum_logratio=sum(r['logratio'] for r in rows),
                           sum_penalty=sum(r['penalty'] for r in rows), success_trained=exact_success(trained),
                           prob_trained=float(np.prod([r['p'] for r in rows])), prob_ref=float(np.prod([r['p_ref'] for r in rows])))
    # the return from every token: the end score plus the penalties from that token on (gamma 1)
    ret, acc = [], 0.0
    for r in reversed(rows):
        acc += r['penalty']
        ret.append(rw_g + acc)
    out['kl_route']['returns'] = list(reversed(ret))
    # what a critic buys (section 3): the exact value V(s_t) of each prefix of the greedy route under the trained policy, with the same
    # per-token rewards (-beta log(pi/pi_ref) on every token, the checker's 1 or 0 at the end; gamma 1), and A_t = G_t - V(s_t).
    # Off the table the policy is the toy, so the penalties are 0 there and the toy's exact success applies.
    f_toy = default_value(TOY)

    def V(pre, s):
        if pre not in trained.table:
            return f_toy(s, len(pre), False)
        if len(pre) == CAP:
            return 1.0 if s == D4 else 0.0
        p = trained.probs(pre)
        v = 0.0
        for a in range(5):
            pen = -beta * math.log(p[a] / TOY[a])
            nxt = (1.0 if s == D4 else 0.0) if a == 4 else V(pre + (a,), mv(s, a))
            v += p[a] * (pen + nxt)
        return v
    pre, s, vals = (), START, []
    for k in gtoks:
        vals.append(V(pre, s))
        pre = pre + (k,)
        if k != 4:
            s = mv(s, k)
    out['kl_route']['values'] = vals
    out['kl_route']['advantages'] = [g - v for g, v in zip(list(reversed(ret)), vals)]
    # the lenient runs' all-equal groups, in blocks of 20 steps, and how many of the late ones were all paid
    lu = np.array([r['uniform'] for r in lruns], float).mean(0)
    out['lenient']['uniform_blocks20'] = [float(lu[i:i + 20].mean()) for i in range(0, steps, 20)]
    # RLOO on the world's group: leave-one-out baselines
    out['group']['rloo'] = [r - (sum(rw) - r) / (len(rw) - 1) for r in rw]

    # ---- real rollouts ----
    d = json.loads((HERE / 'inputs' / 'rollouts_extract.json').read_text())
    g3 = [g for g in d['groups'] if g['pid'] == 3][0]
    m3, sd3, A3 = group_adv(g3['r'])
    out['real'] = dict(model=d['model'], rm=d['rm'], G=d['G'], q3=g3['q'], gold3=g3['gold'], r3=g3['r'], L3=g3['L'],
                       pass3=int(sum(g3['r'])), mean3=m3, std3=sd3, A_pass=float(max(A3)), A_fail=float(min(A3)),
                       drgrpo_pass=float(1 - m3), drgrpo_fail=float(-m3),
                       rm_correct=g3['rm'][0], rm_wrong=g3['rm'][6], L_correct=g3['L'][0], L_wrong=g3['L'][6])
    diff = g3['rm'][0] - g3['rm'][6]
    out['real']['bt_p_correct'] = 1 / (1 + math.exp(-diff))
    out['real']['bt_loss'] = -math.log(out['real']['bt_p_correct'])
    out['real']['rm_wrong_above_correct_in_group3'] = int(sum(1 for i in range(16) for j in range(16)
                                                              if g3['r'][i] == 0 and g3['r'][j] == 1 and g3['rm'][i] > g3['rm'][j]))
    out['real']['pairs_in_group3'] = int(sum(g3['r'])) * (16 - int(sum(g3['r'])))
    # AUC over all 160 answers (every correct against every wrong, ties half)
    pos = [s for g in d['groups'] for s, r in zip(g['rm'], g['r']) if r == 1]
    neg = [s for g in d['groups'] for s, r in zip(g['rm'], g['r']) if r == 0]
    auc = sum((1.0 if a > b else 0.5 if a == b else 0.0) for a in pos for b in neg) / (len(pos) * len(neg))
    out['real']['auc'] = auc
    out['real']['n_correct'] = len(pos)
    out['real']['n_wrong'] = len(neg)
    out['real']['uniform_groups'] = int(sum(1 for g in d['groups'] if len(set(g['r'])) == 1))
    out['real']['groups'] = len(d['groups'])
    out['real']['pass_strict'] = int(sum(sum(g['r']) for g in d['groups']))
    out['real']['pass_last'] = int(sum(sum(g['last']) for g in d['groups']))
    out['real']['pass_any'] = int(sum(sum(g['any']) for g in d['groups']))
    out['real']['any_not_strict'] = int(sum(1 for g in d['groups'] for a, b in zip(g['any'], g['r']) if a == 1 and b == 0))
    (HERE / 'l8_numbers.json').write_text(json.dumps(out, indent=1))
    t = out['train']
    print('toy success', p_succ, out['toy_success_world'])
    print('first-token grad sum', grad_sum, 'after', out['first_token_after'], 'one-step success', out['one_step_success_after'])
    print('all fail K4/8/16', [out[f'p_all_fail_K{K}'] for K in (4, 8, 16)])
    print('train success', t['s0'], t['s20'], t['s50'], t['s100'], t['s200'])
    print('uniform blocks', [round(x, 2) for x in blocks])
    print('length', [round(t['length_mean'][i], 2) for i in (0, 50, 100, 200)])
    print('lenient', out['lenient']['s50'], out['lenient']['s200'])
    print('kl values', [round(v,3) for v in out['kl_route']['values']], 'adv', [round(v,3) for v in out['kl_route']['advantages']]); print('lenient uniform blocks', [round(v,2) for v in out['lenient']['uniform_blocks20']])
    print('kl route', out['kl_route']['tokens'], out['kl_route']['reward'], [round(r['p'],3) for r in out['kl_route']['rows']], out['kl_route']['sum_logratio'], out['kl_route']['sum_penalty'], out['kl_route']['returns'], out['kl_route']['success_trained'])
    print('real', {k: v for k, v in out['real'].items() if k not in ('q3', 'r3', 'L3')})


if __name__ == '__main__':
    main()
