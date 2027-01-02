"""open_prompt.py: the opening's prompt on magpie (3 seeds) and untrained magpie: top token, P(" Lily"), P(" Tom"), logit difference.
Writes out/open_prompt.json. CPU, seconds."""
import json, os, sys
sys.argv = [sys.argv[0]]
import torch
import magpie_checks as C
TEXT = "When Lily and Tom went to the store, Tom gave a lamp to"
ids = torch.tensor([C.T.encode(TEXT).ids]); out = dict(text=TEXT)
for seed in C.SEEDS:
    for final in (True, False):
        m = C.MM.load(C.ckpt(seed, final))
        with torch.no_grad(): lg = m(ids)[0, -1]
        p = lg.softmax(-1); li, to = C.tid("Lily"), C.tid("Tom")
        out[f"seed{seed}_" + ("trained" if final else "untrained")] = dict(top=C.T.id_to_token(int(lg.argmax())).replace("\u0120", " "),
            p_lily=float(p[li]), p_tom=float(p[to]), ld=float(lg[li] - lg[to]))
json.dump(out, open(os.path.join(C.OUT, "open_prompt.json"), "w"), indent=1); print(json.dumps(out, indent=1))
