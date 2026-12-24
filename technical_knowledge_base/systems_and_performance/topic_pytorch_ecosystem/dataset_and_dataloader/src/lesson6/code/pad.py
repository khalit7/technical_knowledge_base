import torch
import torch.nn.functional as F
from torch.nn.utils.rnn import pad_sequence
from torch.utils.data import DataLoader

number = {"e": 0, "h": 1, "s": 2}
words = [torch.tensor([number[c] for c in w]) for w in ("see", "he", "sees")]
pairs = [(w[:-1], w[1:]) for w in words]       # now, next


def collate(items):                            # a list of (x, y)
    xs = [x for x, y in items]
    ys = [y for x, y in items]
    lengths = torch.tensor([len(x) for x in xs])
    x = pad_sequence(xs, batch_first=True)     # fills up with 0
    y = pad_sequence(ys, batch_first=True)
    real = torch.arange(x.shape[1]) < lengths[:, None]
    return x, y, real


x, y, real = next(iter(DataLoader(pairs, batch_size=3, collate_fn=collate)))
print(x)
print(real)

table = torch.tensor([[1., 6., 3.], [2., 1., 2.], [3., 4., 1.]]).log()
losses = F.cross_entropy(table[x].reshape(-1, 3), y.reshape(-1),
                         reduction="none").reshape(3, 3)  # one a place
print(losses)
print(f"all 9 places   {losses.mean():.4f}")
print(f"the 6 real ones {losses[real].mean():.4f}")
