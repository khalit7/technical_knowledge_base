"""Recompute the numbers of the Advanced tab's sections M8, M9, M11 and M12, independently of the page's JavaScript.
(The rest of the old script is in lesson 6, matrix_gradients/src/adv/recompute.py.)

Run from the scratchpad, never inside the repo's uv project:
  uv run --no-project --with numpy --with torch python recompute.py
Writes expected.json beside this file. check_js.mjs runs the page's maths (parts/22b_js_core.js) and compares.

Routes: numpy formulas written by hand (float64), PyTorch autograd (torch.float64) as a second opinion,
and finite differences as a third where it helps. Measured data (timings, memory, the real autograd graph)
come from the scratchpad scripts copied into inputs/measure/ and are summarised here, not re-measured.
"""
import json, math, os
import numpy as np
import torch

torch.set_default_dtype(torch.float64)
HERE = os.path.dirname(os.path.abspath(__file__))
E = {}
fails = []


def check(name, a, b, tol=1e-9):
    a, b = np.asarray(a, float), np.asarray(b, float)
    err = float(np.max(np.abs(a - b))) if a.size else 0.0
    if not err <= tol:
        fails.append((name, err))
    return err


def softmax(z):
    e = np.exp(z - z.max())
    return e / e.sum()


# ---------------- the tiny model of the root page ----------------
W = np.array([[1., 0.], [0., 1.], [1., -2.]]); x = np.array([2., 1.]); y = 2
z = W @ x; p = softmax(z); loss = -math.log(p[y]); onehot = np.eye(3)[y]
gz = p - onehot; gW = np.outer(gz, x); gx = W.T @ gz
J = np.diag(p) - np.outer(p, p)
E["tiny"] = dict(z=z.tolist(), p=p.tolist(), loss=loss, gz=gz.tolist(), gW=gW.tolist(), gx=gx.tolist(), J=J.tolist(),
                 J_rowsums=J.sum(1).tolist())
# torch autograd
Wt = torch.tensor(W, requires_grad=True); xt = torch.tensor(x, requires_grad=True)
Lt = torch.nn.functional.cross_entropy((Wt @ xt)[None], torch.tensor([y]))
Lt.backward()
check("tiny loss", loss, Lt.item()); check("tiny gW", gW, Wt.grad); check("tiny gx", gx, xt.grad)
jx = json.load(open(os.path.join(HERE, "inputs/measure/jax.json")))
check("jax grad_W", gW, jx["grad_W"]); check("jax vjp", gx, jx["vjp_x"])
# central against forward differences on L(z_sat)
def Lz(zs):
    zz = z.copy(); zz[y] = zs
    return -math.log(softmax(zz)[y])
fd = {}
for h in [1e-1, 1e-2, 1e-3, 1e-4]:
    fwd = (Lz(z[y] + h) - Lz(z[y])) / h; cen = (Lz(z[y] + h) - Lz(z[y] - h)) / (2 * h)
    fd["%g" % h] = dict(forward=fwd, central=cen, err_forward=abs(fwd - gz[y]), err_central=abs(cen - gz[y]))
E["fd_zsat"] = fd

# ---------------- the memory animation's chain and schedules ----------------
CH = dict(w=[1.5, -1.2, 0.9, 1.1, -0.8, 1.3, 0.7, -1.4, 1.0, 1.2, -0.9, 0.8, 1.1, -1.3, 0.9, 1.0], h0=0.5, t=0.2)
def chain(n):
    hs = [CH["h0"]]
    for k in range(1, n + 1):
        hs.append(math.tanh(CH["w"][k - 1] * hs[-1]))
    gh = [0.] * (n + 1); gw = [0.] * n; gh[n] = hs[n] - CH["t"]
    for k in range(n, 0, -1):
        a_ = gh[k] * (1 - hs[k] ** 2); gw[k - 1] = a_ * hs[k - 1]; gh[k - 1] = a_ * CH["w"][k - 1]
    return dict(h=hs, loss=0.5 * (hs[n] - CH["t"]) ** 2, gh=gh, gw=gw)
E["chain9"] = chain(9)
wt = torch.tensor(CH["w"][:9], requires_grad=True); hh = torch.tensor(CH["h0"])
for k in range(9):
    hh = torch.tanh(wt[k] * hh)
(0.5 * (hh - CH["t"]) ** 2).backward(); check("chain gw", E["chain9"]["gw"], wt.grad)

def schedule(n, mode, seg=0):
    held = {0}; peak = 1; fw = rc = bw = 0
    stored = lambda k: k == 0 or mode == "all" or (mode == "ckpt" and k % seg == 0)
    keep = mode != "none"
    def ensure(k):
        nonlocal rc, peak
        if k in held:
            return
        j = k - 1
        while j not in held:
            j -= 1
        for i in range(j + 1, k + 1):
            held.add(i); rc += 1; peak = max(peak, len(held))
            if not keep and i - 1 > j:
                held.discard(i - 1)
    for k in range(1, n + 1):
        held.add(k); fw += 1; peak = max(peak, len(held))
        if not stored(k - 1):
            held.discard(k - 1)
    if mode == "infer":
        return dict(peak=peak, fw=fw, rc=rc, bw=bw)
    for k in range(n, 0, -1):
        ensure(k); ensure(k - 1); bw += 1; peak = max(peak, len(held)); held.discard(k)
    return dict(peak=peak, fw=fw, rc=rc, bw=bw)
SCH = {}
for n in [4, 9, 16]:
    for mode, seg in [("infer", 0), ("all", 0), ("none", 0)] + [("ckpt", s) for s in (2, 3, 4)]:
        SCH["%d_%s_%d" % (n, mode, seg)] = schedule(n, mode, seg)
E["schedules"] = SCH

# ---------------- the measurements (copied from the scratchpad runs) ----------------
M = os.path.join(HERE, "inputs/measure")
fl = json.load(open(os.path.join(M, "cost_flops.json")))
cfg = fl["cfg"]; tok = cfg["B"] * cfg["T"]
mm_f = 2 * tok * (fl["params_nonemb"] - cfg["L"] * (4 * cfg["d"] + cfg["f"] + cfg["d"]) - 2 * cfg["d"] + cfg["V"] * cfg["d"])  # matmul weights only
E["flops"] = dict(fwd=fl["fwd"], bwd=fl["bwd"], ratio=fl["bwd"] / fl["fwd"], ckpt1_total=fl["ckpt1_total"],
                  ckpt1_extra=fl["ckpt1_total"] - fl["fwd"] - fl["bwd"], params=fl["params"], params_nonemb=fl["params_nonemb"],
                  kaplan_6N=fl["kaplan_6N"], attn_fwd=4 * cfg["B"] * cfg["T"] ** 2 * cfg["d"] * cfg["L"],
                  mm_fwd_pred=mm_f, fwd_by=fl["fwd_by"], bwd_by=fl["bwd_by"])
check("attention bmm flops", E["flops"]["attn_fwd"], fl["fwd_by"]["aten.bmm"], 0.5)
check("matmul flops", mm_f, fl["fwd_by"]["aten.mm"], 0.5)
# the recompute skips each block's last matmul (W2): early stop of non-reentrant checkpointing
last_mm = 2 * tok * cfg["d"] * cfg["f"] * cfg["L"]
check("ckpt extra = blocks' forward minus W2", fl["fwd"] - 2 * tok * cfg["V"] * cfg["d"] - last_mm, E["flops"]["ckpt1_extra"], 0.5)
mem = {m: json.load(open(os.path.join(M, "memtl_%s.json" % m))) for m in ["nograd", "none", "ckpt2", "ckpt1"]}
sv = json.load(open(os.path.join(M, "savedops.json")))
E["memory"] = {m: dict(held=v["held_after_fwd"], peak=v["peak_over_base"], ops=v["n_ops"]) for m, v in mem.items()}
E["memory"]["saved_by_graph_walk"] = sv["total_saved_bytes"]
E["saved_by_op"] = sv["by_op"]
check("graph walk equals MPS held (MiB, 0.5)", sv["total_saved_bytes"] / 2 ** 20, mem["none"]["held_after_fwd"] / 2 ** 20, 0.5)
# predicted per-block saved floats, from the graph (fp32): see the page's table
B_, T_, d_, f_, h_ = cfg["B"], cfg["T"], cfg["d"], cfg["f"], cfg["h"]
per_block = (8 * B_ * T_ * d_ + 2 * B_ * T_ * f_ + h_ * B_ * T_ * T_) * 4 + T_ * T_  # 8 (BTd) + 2 (BTf) + probabilities, plus the bool mask
head = (B_ * T_ * cfg["V"] + 2 * B_ * T_ * d_) * 4                                  # log-softmax output; final norm input and output
E["per_block_saved_bytes"] = per_block; E["head_saved_bytes"] = head
check("saved = 8 blocks + head (MiB, 0.2; the rest is norm statistics and targets)", (cfg["L"] * per_block + head) / 2 ** 20, sv["total_saved_bytes"] / 2 ** 20, 0.2)
tm = json.load(open(os.path.join(M, "timing2.json")))
E["timing"] = {m: tm[m] for m in ["none", "ckpt2", "ckpt1"]}
gr = json.load(open(os.path.join(M, "graph.json")))
E["graph"] = dict(n_nodes=gr["n_nodes"], n_acc=gr["n_accumulate"], loss=gr["loss"], saved=gr["saved_unique_nonparam_bytes"])

json.dump(E, open(os.path.join(HERE, "expected.json"), "w"), indent=1)
print("checks failed:", fails if fails else "none")
print("flops ratio", E["flops"]["ratio"], "ckpt extra", E["flops"]["ckpt1_extra"] / 1e9)
