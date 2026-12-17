"""overlap_loss.py: robin-base's story-token loss on the held-out gold stories, split into those found in its
pretraining text (overlap.py's search) and the rest. CPU:  $P overlap_loss.py   (writes out/overlap_loss.json)"""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.argv = ["x"]
import importlib.util  # noqa: E402
import torch  # noqa: E402
import torch.nn.functional as F  # noqa: E402
src = open(os.path.join(HERE, "overlap.py")).read().split("\nout = {}")[0]   # the search only, not its loop
ov = {"__file__": os.path.join(HERE, "overlap.py")}; exec(compile(src, "overlap.py", "exec"), ov)
C, S = ov["C"], ov["S"]
held = S.load_pool("heldout")
res = {}
with torch.no_grad():
    for name in ("robin-base", "robin-sft"):
        m = C.load(name, "cpu").float()
        acc = {True: [0.0, 0], False: [0.0, 0]}
        for e in held:
            f = bool(ov["found"](e["story"]))
            ids, mask = C.chat_example(e["words"], e["story"])
            lg = m(torch.tensor([ids[:-1]]))[0][0]
            l = F.cross_entropy(lg, torch.tensor(ids[1:]), reduction="none")
            k = [t for t, mm in enumerate(mask) if mm][:-1]          # story tokens, <|end|> left out
            acc[f][0] += float(l[k].sum()); acc[f][1] += len(k)
        res[name] = {"in_pretraining": round(acc[True][0] / acc[True][1], 4), "not": round(acc[False][0] / acc[False][1], 4)}
        print(name, res[name], flush=True)
json.dump(res, open(os.path.join(HERE, "out/overlap_loss.json"), "w"), indent=1)
