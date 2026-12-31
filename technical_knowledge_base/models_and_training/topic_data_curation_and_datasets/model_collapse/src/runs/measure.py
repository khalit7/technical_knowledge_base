"""Measure one saved sparrow on the held-out real text (2.0M tokens of FineWeb rows no generation trained on).
  bpb_heldout   bits per byte: total -log2 p(next token) over every token that is not <|endoftext|>, / the text's bytes
  rare_mass     the model's probability on the rare set, averaged over the same positions: mean of sum_{v in rare} p(v | context)
                (a calibrated model gives about the rare set's real share, 0.0427 on this text)
  bits_rare, bits_common   bits per token at the positions whose true next token is rare / is not rare
Windows: the held-out tokens with <|endoftext|> in front, cut into non-overlapping windows of 1,025 (1,024 predictions each)."""
import json, torch, torch.nn.functional as F
from common import *
from sample import load_model

HERE = os.path.dirname(os.path.abspath(__file__))


@torch.no_grad()
def measure(run):
    R = json.load(open(os.path.join(HERE, "..", "data", "rare.json")))
    m = load_model(run); dev = "cuda"
    h, _ = load_tok("heldout"); s = torch.from_numpy(np.concatenate([[EOT], np.array(h)]).astype(np.int64))
    n = (len(s) - 1) // 1024; x = s[:n * 1024].view(n, 1024); y = s[1:n * 1024 + 1].view(n, 1024)
    rare = torch.zeros(16384, dtype=torch.bool, device=dev); rare[R["rare"]] = True
    bits = bits_r = bits_c = mass = 0.0; cnt = cnt_r = 0
    for i in range(0, n, 16):
        xb, yb = x[i:i + 16].to(dev), y[i:i + 16].to(dev)
        with torch.autocast("cuda", torch.bfloat16):
            lg = m(xb).float()
        lp = torch.log_softmax(lg, -1)
        nll = -lp.gather(-1, yb[..., None])[..., 0] / math.log(2)
        keep = yb != EOT; isr = rare[yb] & keep
        bits += nll[keep].sum().item(); cnt += keep.sum().item()
        bits_r += nll[isr].sum().item(); cnt_r += isr.sum().item(); bits_c += nll[keep & ~isr].sum().item()
        mass += lp.exp()[..., rare].sum(-1)[keep].sum().item()
    return dict(run=run, bpb_heldout=bits / R["heldout_bytes"], rare_mass=mass / cnt, rare_share_true=cnt_r / cnt,
                bits_rare=bits_r / cnt_r, bits_common=bits_c / (cnt - cnt_r), positions=cnt)


import math
if __name__ == "__main__":
    import sys
    for r in sys.argv[1:]: print(json.dumps(measure(r)))
