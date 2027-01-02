"""answer_acts.py: the residual stream at the LAST token of the country question "Q: Which country does <name> live in? A:"
(reading point B: where magpie must produce the country), for every person, at 7 points (embedding, after blocks 1-6).
Usage: python answer_acts.py <checkpoint.pt> <out.npz>   -> Xq [600, 7, 384]. CPU, seconds."""
import sys
import numpy as np
import acts as A, model as M

if __name__ == "__main__":
    m = M.load(sys.argv[1], A.DEV)
    Xq = A.name_acts(m, frames=[A.Q_COUNTRY])[:, 0]
    assert np.isfinite(Xq).all()
    np.savez_compressed(sys.argv[2], Xq=Xq)
    print(sys.argv[2], Xq.shape)
