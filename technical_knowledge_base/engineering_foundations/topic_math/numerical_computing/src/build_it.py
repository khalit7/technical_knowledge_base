# --- 1
import numpy as np

def to_format(x, exponent_bits, fraction_bits):
    """The nearest number the format holds."""
    x = np.asarray(x, dtype=np.float64)
    offset = 2 ** (exponent_bits - 1) - 1          # the toy: 3, the "plus 3" of section 1
    E = np.frexp(x)[1] - 1                         # frexp(x) = (fraction from 0.5 to 1, power above x)
    E = np.maximum(E, 1 - offset)                  # the lowest gap goes on down to 0
    gap = 2.0 ** (E - fraction_bits)
    y = np.round(x / gap) * gap                    # nearest; a tie goes to last bit 0 (section 3)
    largest = (2 - 2.0 ** -fraction_bits) * 2.0 ** offset   # toy: 1.75 * 8 = 14
    return np.where(np.abs(y) > largest, np.copysign(np.inf, y), y)

print(to_format([2.408, 1.5625, 9.0, 15.0, 0.03], 3, 2))     # the toy
print(to_format(2.40760596, 5, 10), to_format(2.40760596, 8, 7))
# --- 2
import torch

rng = np.random.default_rng(0)
x = (rng.normal(size=100_000) * 10.0 ** rng.integers(-9, 6, 100_000)).astype(np.float32)
for name, dtype, e, f in [("fp16", torch.float16, 5, 10), ("bf16", torch.bfloat16, 8, 7)]:
    same = to_format(x, e, f) == torch.tensor(x).to(dtype).double().numpy()
    print(name, same.sum(), "of", same.size, "agree with PyTorch")
# --- 3
import torch.nn.functional as F

def naive_loss(z, came):
    q = np.exp(z) / np.exp(z).sum()
    return -np.log(q[came])

def stable_loss(z, came):
    m = z.max()
    return (m - z[came]) + np.log(np.exp(z - m).sum())

np.seterr(all="ignore")                            # do not print the overflow warnings
big = np.array([1000, 999, 0], dtype=np.float32)
for came, word in enumerate(["cat", "dog", "sat"]):
    theirs = F.cross_entropy(torch.tensor(big), torch.tensor(came)).item()
    mine = f"naive {naive_loss(big, came):8.4f}  stable {stable_loss(big, came):9.4f}"
    print(f"{word}  {mine}  PyTorch {theirs:9.4f}")
# --- 4
for dtype in [torch.float32, torch.float16, torch.bfloat16]:
    info = torch.finfo(dtype)
    x = torch.tensor([2.4, 1000], dtype=dtype)
    gaps = torch.nextafter(x, torch.full_like(x, float("inf"))) - x
    print(f"{info.dtype:8}  eps {info.eps:.3g}  largest {info.max:.4g}", end="  ")
    print(f"gap at 2.4: {gaps[0]:.2g}  gap at 1000: {gaps[1]:.2g}")
# --- 5
import grown                                       # grown.py: the trained weights and the text

def naive(z, came):
    q = torch.exp(z) / torch.exp(z).sum(-1, keepdim=True)
    return -torch.log(q[torch.arange(len(z)), came])

def stable(z, came):
    return F.cross_entropy(z, came, reduction="none")

for dtype in [torch.float32, torch.float16, torch.bfloat16]:
    for f in [stable, naive]:
        L = [f(grown.scores(dtype, b), grown.came[b]) for b in grown.batches()]
        L = torch.cat(L).double()
        finite = torch.isfinite(L).double().mean()
        print(f"{str(dtype)[6:]:8} {f.__name__:6}  {finite:6.1%} finite  mean {L.mean():.4f}")
# --- 6
def loss(w, dtype):                                # w: sat's weight for dogs, today -2
    z = np.array([2, 1, 2 + w], dtype=dtype)       # the scores after 2 cats and 1 dog
    return stable_loss(z, 2)

true = np.exp(0) / np.exp([2, 1, 0]).sum() - 1     # sat's q - y, times 1 dog: -0.910
for exponent in range(-1, -10, -1):
    row = []
    for dtype in [np.float32, np.float64]:
        w, nudge = dtype(-2), dtype(10.0 ** exponent)
        slope = (loss(w + nudge, dtype) - loss(w - nudge, dtype)) / (2 * nudge)
        row.append(f"{slope:9.6f}  off by {abs(slope / true - 1):7.1e}")
    print(f"10^{exponent}   32 bits {row[0]}   64 bits {row[1]}")
# --- 7
def too_far(a, b, rtol, atol):                     # what assert_close tests, entry by entry
    return (a - b).abs() > atol + rtol * b.abs()

settings = [(1.3e-6, 0), (0, 1.3e-6), (1.3e-6, 1e-5)]
failed, tested = np.zeros(3, dtype=int), 0
for b in grown.batches():
    z32, z64 = grown.scores(torch.float32, b).double(), grown.scores(torch.float64, b)
    failed += [too_far(z32, z64, r, a).sum().item() for r, a in settings]
    tested += z64.numel()
for (r, a), n in zip(settings, failed):
    print(f"rtol {r:.1e}  atol {a:.1e}   {n:11,} of {tested:,} scores fail")
