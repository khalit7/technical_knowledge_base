"""lens.py: reading a model's guess after every block (the logit lens), and through a fitted translator per depth.

plain lens      : the last norm and the output table applied to the stream after block l, as if the model stopped there.
translator lens : a straight-line (affine) map from the stream after block l to the normalised stream the output table really gets,
                  fitted by ridge regression on other text (a least-squares cousin of the tuned lens of Belrose et al. 2023,
                  which trains the map on the KL to the final prediction instead).
Both are scored on held-out text by how often their first guess is the model's own final first guess."""
import torch


class Ridge:
    """Affine regression y = a + x M, accumulated in float64 one batch at a time."""
    def __init__(s, d, dev):
        s.xx = torch.zeros(d + 1, d + 1, dtype=torch.float64, device=dev); s.xy = torch.zeros(d + 1, d, dtype=torch.float64, device=dev)

    def add(s, x, y):
        x = torch.cat([x, x.new_ones(len(x), 1)], 1).double(); s.xx += x.T @ x; s.xy += x.T @ y.double()

    def solve(s, lam=1e-4):
        r = lam * s.xx.diagonal()[:-1].mean() * torch.ones(len(s.xx), dtype=torch.float64, device=s.xx.device); r[-1] = 0
        return torch.linalg.solve(s.xx + r.diag(), s.xy).float()


def study(streams, norm, table, fit_batches, test_batches, skip=8):
    """streams(ids) -> list of (B,T,d): the stream after 0..L blocks (before the last norm). ids batches: (B,T+1).
    skip: leave out the first `skip` positions of each window. Returns one row per depth."""
    maps, n = None, 0
    for b in fit_batches:
        h = [x[:, skip:].reshape(-1, x.shape[-1]).float() for x in streams(b[:, :-1])]
        if maps is None:
            maps = [Ridge(h[0].shape[-1], h[0].device) for _ in h]
        y = norm(h[-1]); n += len(y)
        for m, x in zip(maps, h):
            m.add(x, y)
    M = [m.solve() for m in maps]
    tot = [dict(plain_same=0, trans_same=0, plain_right=0, trans_right=0, plain_loss=0., trans_loss=0.) for _ in M]; k = 0
    for b in test_batches:
        h = [x[:, skip:].reshape(-1, x.shape[-1]).float() for x in streams(b[:, :-1])]
        true = b[:, 1 + skip:].reshape(-1); final = (norm(h[-1]) @ table.T).argmax(-1); k += len(true)
        for t, m, x in zip(tot, M, h):
            for name, z in (("plain", norm(x) @ table.T), ("trans", x @ m[:-1] + m[-1])):
                z = z if name == "plain" else z @ table.T
                g = z.argmax(-1)
                t[name + "_same"] += (g == final).sum().item(); t[name + "_right"] += (g == true).sum().item()
                t[name + "_loss"] += torch.nn.functional.cross_entropy(z, true, reduction="sum").item()
    return dict(fit_tokens=n, test_tokens=k, depths=[{a: v / k for a, v in t.items()} for t in tot])
