"""The simulated support inbox: thousands of messages whose rule is known, so the best possible score is known too.

    from inbox import make_inbox, CLUES, best_possible
    box = make_inbox(seed=0)            # a dict of NumPy arrays, one entry per message, in order of arrival
    X, y = box['X'], box['urgent']      # X has one message per row and the six CLUES as columns
    box['p']                            # the true probability that each message is urgent: no model can know more

The rule: one line for new customers (account under 30 days), another for regulars; sigmoid turns the score into a probability.
    new customer:  score = -7.0 + 0.35 * hours + 1.00 * marks + 0.01 * order value
    regular:       score =  0.5 - 0.80 * hours                + 0.01 * order value
Waiting makes a new customer's message more likely to be urgent and a regular's less; exclamation marks count only for new customers.
Length and number of earlier messages do not matter for urgency. Run this file to print a summary and a few messages."""
import numpy as np

CLUES = ['words', 'hours', 'marks', 'account_days', 'order_value', 'earlier']
CLUE_NAMES = ['length in words', 'hours waited', 'exclamation marks', 'account age in days', 'order value', 'earlier messages']
TOPICS = ['delivery', 'refund', 'login', 'damaged', 'praise']
NEW_DAYS = 30           # an account younger than this is a new customer
DAYS = 180              # the inbox covers 180 days
PACE = (0.2, 2.5, 0.625)    # in 'minutes_pace' one customer in five takes 2.5 times as long, every time; the others 0.625 times: 1 on average
RULE = {'new': dict(start=-7.0, hours=0.35, marks=1.0, order_value=0.01), 'regular': dict(start=0.5, hours=-0.80, marks=0.0, order_value=0.01)}
TOPIC_MINUTES = {'delivery': 0, 'refund': 9, 'login': -4, 'damaged': 15, 'praise': -6}
RULE_CHANGE = 0.4      # the strength of the rule change that lesson 2's split by time uses (off unless asked for)
NOISE_SHAPE = 9         # solving times are the expected minutes times a Gamma(9)/9: always positive, sd one third of the expected time


def sigmoid(z):
    return 1 / (1 + np.exp(-np.asarray(z, float)))


def true_score(hours, marks, account_days, order_value, day=None, rule_change=0.0):
    """The score z of the rule. rule_change (on request) makes waiting count more, for regulars too, as the days pass."""
    n, r = RULE['new'], RULE['regular']
    z = np.where(np.asarray(account_days) < NEW_DAYS, n['start'] + n['hours'] * hours + n['marks'] * marks, r['start'] + r['hours'] * hours) + n['order_value'] * order_value
    return z if not rule_change else z + rule_change * np.asarray(hours) * np.asarray(day) / DAYS


def true_minutes(words, topic):
    """Expected minutes to solve: 5, plus 1.4 per word (the line of the four times), plus the topic's own minutes."""
    return 5 + 1.4 * np.asarray(words) + np.array([TOPIC_MINUTES[t] for t in TOPICS])[topic]


def make_inbox(messages=6000, seed=0, wrong_labels=0.0, rule_change=0.0):
    """Returns the inbox. wrong_labels: share of labels flipped by a careless hand (the clean ones stay in 'urgent_true').

    Urgent or not is drawn for each message on its own, so p is the best anybody can know. Messages from one customer share the account age,
    the open order's value and, in 'minutes_pace' only, a hidden pace: a model that recognises the customer can then beat every honest one."""
    r = np.random.default_rng([7, seed]); n_c = messages          # more customers than needed; cut after sorting
    count = 1 + r.geometric(0.36, n_c); count = np.minimum(count, 12); c = np.repeat(np.arange(n_c), count)
    keep = np.searchsorted(np.cumsum(count), messages, 'left') + 1; c = c[c < keep][:messages]; k = keep
    first = np.floor(DAYS * r.random(k)).astype(int)
    new = r.random(k) < 0.45 + 0.20 * first / DAYS                # the shop grows: the share of new customers rises from 45% to 65%
    age0 = np.where(new, r.integers(0, NEW_DAYS, k), NEW_DAYS + r.gamma(1.6, 220, k).astype(int))
    value = np.round(np.minimum(np.exp(r.normal(3.7, 0.7, k)), 400), 2)                    # the customer's open order
    prior = np.where(new, 0, r.poisson(2.0, k)); slow = r.random(k) < PACE[0]
    start = np.r_[0, np.flatnonzero(np.diff(c)) + 1]; index = np.arange(messages) - np.repeat(start, np.diff(np.r_[start, messages]))
    gap = r.integers(0, 6, messages); gap[start] = 0; later = np.cumsum(gap); later = later - np.repeat(later[start], np.diff(np.r_[start, messages]))
    day = np.minimum(first[c] + later, DAYS - 1); account = age0[c] + day - first[c]
    hours = np.round(np.minimum(r.gamma(1.5, 6.5 + 1.5 * day / DAYS, messages), 60), 1)    # waits grow a little: mean 9.8 to 12 hours
    marks = np.minimum(r.poisson(1.2, messages), 8); words = 4 + np.round(r.gamma(2.2, 9, messages)).astype(int); topic = r.choice(5, messages, p=[.34, .22, .16, .18, .10])
    p = sigmoid(true_score(hours, marks, account, value[c], day, rule_change))
    y = (r.random(messages) < p).astype(int)
    expected = true_minutes(words, topic); minutes = np.round(expected * r.gamma(NOISE_SHAPE, 1 / NOISE_SHAPE, messages), 1)
    paced = np.round(minutes * np.where(slow[c], PACE[1], PACE[2]), 1)
    left_open = r.random(messages) < 0.01; logged = np.where(left_open, minutes + np.round(r.uniform(240, 1200, messages)), minutes)
    escalated = np.where(y == 1, r.random(messages) < 0.90, r.random(messages) < 0.03).astype(int)     # the leak: written down after somebody had read the message
    characters = np.round(words * r.normal(5.6, 0.35, messages)).astype(int)                             # says the same thing as words
    flip = r.random(messages) < wrong_labels; o = np.argsort(day + r.random(messages) * 0.999, kind='stable')
    box = dict(X=np.c_[words, hours, marks, account, value[c], prior[c] + index].astype(float), urgent=np.where(flip, 1 - y, y), urgent_true=y, p=p, day=day, customer=c, topic=topic,
               minutes=minutes, minutes_logged=logged, minutes_pace=paced, minutes_expected=expected, left_open=left_open.astype(int), escalated=escalated, characters=characters)
    return {k_: v[o] for k_, v in box.items()}


def log_loss(y, q):
    q = np.clip(q, 1e-12, 1 - 1e-12); return float(-np.mean(y * np.log(q) + (1 - y) * np.log(1 - q)))


def best_possible(p, y=None):
    """What a model that knew the rule would score: expected accuracy and loss (nats). With y, also what it scores on these very labels."""
    out = dict(accuracy=float(np.maximum(p, 1 - p).mean()), loss=float(-(p * np.log(p) + (1 - p) * np.log(1 - p)).mean()))
    if y is not None:
        out.update(accuracy_here=float(((p > .5) == y).mean()), loss_here=log_loss(y, p))
    return out


def with_products(X):
    """The six clues, whether the customer is new, and that times hours and marks: with these three columns a line can express the rule exactly."""
    new = (X[:, 3] < NEW_DAYS).astype(float)
    return np.c_[X, new, new * X[:, 1], new * X[:, 2]]


def split_by_customer(box, held_out=0.3, seed=0):
    """Two index arrays, training and held out, with no customer on both sides."""
    ids = np.random.default_rng([11, seed]).permutation(np.unique(box['customer'])); out = np.isin(box['customer'], ids[:int(len(ids) * held_out)])
    return np.flatnonzero(~out), np.flatnonzero(out)


if __name__ == '__main__':
    b = make_inbox(); print(len(b['p']), 'messages,', len(np.unique(b['customer'])), 'customers, urgent', round(b['urgent'].mean(), 3), best_possible(b['p'], b['urgent']))
    print('  '.join(CLUES), ' topic  urgent  p  minutes')
    for i in range(6):
        print(b['X'][i], TOPICS[b['topic'][i]], b['urgent'][i], round(b['p'][i], 3), b['minutes'][i])
