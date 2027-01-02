"""common.py: shared helpers for lesson 6's condensing scripts (reading l6_atp.py's raw output)."""
import torch

COLS = ["start", "first piece", "middle pieces", "last piece", " lives", " in", " the", " town", " of"]


def colmap(n, nm):
    """prompt position -> one of the 9 columns (lesson 5's layout); middle pieces share column 2"""
    out = []
    for t in range(n):
        if t == 0: out.append(0)
        elif t == 1: out.append(1)
        elif t < nm: out.append(2)
        elif t == nm: out.append(3)
        else: out.append(4 + (t - nm - 1))
    return out


def ld(x): return x[..., 0] - x[..., 1]


def shares(row, dname, group, kind="atp"):
    """(exact share, estimate share) tensors for a group; positive = the node matters (restored in denoising, lost in noising)"""
    R = row[dname]; total = float(ld(row["clean"]) - ld(row["corr"])); b = float(ld(R["base"]))
    sign = 1.0 if dname == "denoise" else -1.0
    ex = sign * (ld(R[f"exact_{group}"]) - b) / total
    es = sign * ld(R[f"{kind}_{group}"]) / total
    return ex, es


def to_cols(t, n, nm, pos_axis=1):
    """average a [..., n, ...] tensor's position axis into the 9 columns"""
    cm = torch.tensor(colmap(n, nm))
    t = t.movedim(pos_axis, 0)
    out = torch.zeros((9,) + t.shape[1:])
    for c in range(9):
        out[c] = t[cm == c].mean(0)
    return out.movedim(0, pos_axis)
