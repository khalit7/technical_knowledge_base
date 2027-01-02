"""slot_bias_tuned.py: section 3's bias measure at the answer slot of the 600 country questions, for the logit lens and the
general tuned lens: KL(average output || average reading) per reading, seeds 0 to 2, trained (step 7,539) and untrained (step 0).
Writes src/l4/out/slot_bias_tuned.json. CPU."""
import os, json, torch
from lens_lib import *
torch.set_num_threads(8)
out = {}
for st in (7539, 0):
    for s in (0, 1, 2):
        R = load_reads(s, st); H = Head(s, st); T = Tuned(); T.load_state_dict(torch.load(os.path.join(L4, f"tuned_s{s}_{st}.pt"), map_location="cpu")["state"])
        X = torch.as_tensor(R["world"][600:1200]).float()
        with torch.no_grad():
            pbar = H(X[:, 6]).softmax(-1).mean(0)
            def bias(q): return float((pbar * (pbar.log() - q.mean(0).log())).sum())
            out[f"{s}_{st}"] = dict(logit=[round(bias(H(X[:, b]).softmax(-1)), 4) for b in range(7)],
                                    tuned=[round(bias(H(T(X[:, b], b)).softmax(-1)), 4) for b in range(7)])
        print(s, st, out[f"{s}_{st}"], flush=True)
json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "out", "slot_bias_tuned.json"), "w"))
