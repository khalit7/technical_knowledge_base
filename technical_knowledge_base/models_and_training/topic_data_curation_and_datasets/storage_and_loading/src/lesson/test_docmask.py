"""CPU test of the document mask: a window holding two documents must give, for each document, the same per-token
losses as that document alone (plain causal path, positions from 0). Also shows that plain concatenation does NOT.
usage: python -B test_docmask.py [--flex]"""
import sys, numpy as np, torch, torch.nn.functional as F
from docmask import DocSparrow, SparrowConfig, positions, bool_mask_for, block_mask_for
sys.path.insert(0, __import__("docmask").W)
import world

torch.manual_seed(0); torch.set_num_threads(4)
m = DocSparrow(SparrowConfig(layers=2, width=128, heads=2, ctx=1024)).eval()
data = np.memmap(world.path("tok", "fineweb") + ".bin", dtype=np.uint16, mode="r")
st = np.fromfile(world.path("tok", "fineweb") + ".idx", dtype=np.int64)
# two real FineWeb-row documents, each stored as t1..tn EOT; a unit is EOT t1..tn (inputs) -> t1..tn EOT (targets)
units = []
long = [d for d in range(100) if st[d + 1] - st[d] > 400][:2]
for d in long:
    doc = data[st[d]:st[d + 1]].astype(np.int64)
    u = np.concatenate([[0], doc])
    units.append((u[:-1][:300], u[1:][:300]))                  # first 300 positions of each, enough for the test
inp = torch.tensor(np.concatenate([units[0][0], units[1][0]]))[None]
tgt = torch.tensor(np.concatenate([units[0][1], units[1][1]]))[None]
seg = torch.tensor([0] * 300 + [1] * 300)[None]
assert positions(seg)[0, 299].item() == 299 and positions(seg)[0, 300].item() == 0

def nll(logits, t): return F.cross_entropy(logits[0].float(), t[0], reduction="none")
with torch.no_grad():
    alone = [nll(m(torch.tensor(u[0])[None]), torch.tensor(u[1])[None]) for u in units]
    sdpa = nll(m(inp, seg, bool_mask_for(seg), "sdpa"), tgt)
    plain = nll(m(inp), tgt)
    out = {"sdpa_doc1_maxdiff": float((sdpa[:300] - alone[0]).abs().max()), "sdpa_doc2_maxdiff": float((sdpa[300:] - alone[1]).abs().max()),
           "plain_doc2_maxdiff": float((plain[300:] - alone[1]).abs().max()),
           "doc2_mean_loss_alone": float(alone[1].mean()), "doc2_mean_loss_docmask": float(sdpa[300:].mean()), "doc2_mean_loss_plain": float(plain[300:].mean())}
    if "--flex" in sys.argv:
        fx = nll(m(inp, seg, block_mask_for(seg), "flex"), tgt)
        out["flex_doc1_maxdiff"] = float((fx[:300] - alone[0]).abs().max()); out["flex_doc2_maxdiff"] = float((fx[300:] - alone[1]).abs().max())
print(out)
assert out["sdpa_doc1_maxdiff"] < 1e-4 and out["sdpa_doc2_maxdiff"] < 1e-4, "document mask does not isolate documents"
assert out["plain_doc2_maxdiff"] > 1e-3, "plain concatenation should differ"
if "--flex" in sys.argv: assert out["flex_doc1_maxdiff"] < 1e-3 and out["flex_doc2_maxdiff"] < 1e-3
print("PASS")
