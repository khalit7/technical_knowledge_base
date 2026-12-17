"""layout_loss.py: robin-base's and robin-sft's loss on the story tokens of the 200 held-out gold stories, the same
tokens under three layouts: in the chat template with the request, in the template with the request removed
(<|user|><|assistant|> then the story), and as a plain story after <|endoftext|> (as in pretraining). <|end|> and
<|endoftext|> are not counted. CPU:  $P layout_loss.py   (writes out/layout_loss.json)"""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.normpath(os.path.join(HERE, "../../src/world")))
import torch  # noqa: E402
import torch.nn.functional as F  # noqa: E402
import common as C  # noqa: E402
import sft as S  # noqa: E402

torch.set_num_threads(8)
held = S.load_pool("heldout")
LAY = {"template with request": lambda w: C.prompt_ids(w), "template, request removed": lambda w: [C.USER, C.ASSISTANT],
       "plain story": lambda w: [C.EOT]}
res = {}
with torch.no_grad():
    for name in ("robin-base", "robin-sft"):
        m = C.load(name, "cpu").float(); res[name] = {}
        for lay, pre in LAY.items():
            tot = n = 0
            for e in held:
                p = pre(e["words"]); st = C.encode(e["story"]); ids = (p + st)[:C.CTX + 1]
                lg = m(torch.tensor([ids[:-1]]))[0][0]
                l = F.cross_entropy(lg, torch.tensor(ids[1:]), reduction="none")[len(p) - 1:]
                tot += float(l.sum()); n += l.numel()
            res[name][lay] = round(tot / n, 4)
        print(name, res[name], flush=True)
json.dump(res, open(os.path.join(HERE, "out/layout_loss.json"), "w"), indent=1)
