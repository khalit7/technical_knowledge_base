"""q8_quality.py: section 6's comparisons, from the per-position arrays and answers q8_runs.py kept outside the repo
(~/kb_data/inference/l8/<config>_ppl.npz and <config>_eval.json). For each configuration against bf16 on
FlashAttention 2 (the reference): perplexity change, the share of the 90,024 positions whose most likely next token
(top-1) is the same as the reference's, the mean change in the log-probability of the true next token, and the share of
the 160 edit answers and 300 arithmetic answers that are word for word the reference's. The noise floor: bf16 on
FlashInfer against bf16 on FlashAttention 2 (same weights, different attention code), and the reference's eval2 (the
same eval run again on the same server). CPU only. Writes runs/q8_quality.json.
"""
import json, os, re
from math import comb
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.dirname(HERE)
BIG = os.path.expanduser("~/kb_data/inference/l8")
CFGS = ["bf16_fi", "fp8", "kvfp8_fi", "awq", "awq_triton", "nvfp4", "kvfp8_e5m2", "kvfp8_skip", "kvfp8_pth"]


def npz(c):
    p = os.path.join(BIG, f"{c}_ppl.npz")
    return np.load(p) if os.path.exists(p) else None


def ev(c, k="eval"):
    p = os.path.join(BIG, f"{c}_{k}.json")
    return json.load(open(p)) if os.path.exists(p) else None


ref, refe = npz("bf16"), ev("bf16")
AR = [json.loads(l)["answer"] for l in open(os.path.join(SRC, "inputs", "arith.jsonl"))]


def right(txt, a):                                 # the same parse as q8_runs.py
    m = re.search(r"-?\d[\d,]*", txt.replace("\u202f", "").replace(" ", ""))
    return bool(m) and int(m.group(0).replace(",", "")) == a


def mcnemar(b, c):                                 # exact two-sided p for b against c discordant pairs
    n = b + c
    if n == 0:
        return 1.0
    k = min(b, c)
    return min(1.0, 2 * sum(comb(n, i) for i in range(k + 1)) / 2 ** n)


import difflib
WORLD = os.path.abspath(os.path.join(SRC, "..", "..", "src", "world"))
_ids = [json.loads(l)["id"] for l in open(os.path.join(WORLD, "workloads", "edit.jsonl"))]
_tr = {json.loads(l)["id"]: json.loads(l)["truth"] for l in open(os.path.join(SRC, "inputs", "edit_truth.jsonl"))}
TRUTH = [_tr[i] for i in _ids]


def ops(a, b):                                     # the same word-level count as q8_runs.py's words_diff
    sm = difflib.SequenceMatcher(a=a.split(), b=b.split(), autojunk=False)
    return sum(max(i2 - i1, j2 - j1) for tag, i1, i2, j1, j2 in sm.get_opcodes() if tag != "equal")


out = {"doc": __doc__, "reference": "bf16 (FlashAttention 2)", "positions": int(ref["logprob"].size), "vs_reference": {}}


def compare(a, ae, name, ref=ref, refe=refe):
    r = {}
    if a is not None:
        r["ppl"] = float(np.exp(-a["logprob"].mean()))
        r["ppl_change_pct"] = float(100 * (np.exp(-a["logprob"].mean()) / np.exp(-ref["logprob"].mean()) - 1))
        r["top1_same"] = float((a["top1"] == ref["top1"]).mean())
        r["top1_differ_n"] = int((a["top1"] != ref["top1"]).sum())
        r["logprob_change_mean"] = float((a["logprob"] - ref["logprob"]).mean())
        r["logprob_change_abs_mean"] = float(np.abs(a["logprob"] - ref["logprob"]).mean())
    if ae is not None:
        r["edit_same"] = sum(x == y for x, y in zip(ae["edit"], refe["edit"]))
        r["arith_same"] = sum(x == y for x, y in zip(ae["arith"], refe["arith"]))
        r["edit_n"], r["arith_n"] = len(ae["edit"]), len(ae["arith"])
        rr = [right(t, a) for t, a in zip(refe["arith"], AR)]
        cr = [right(t, a) for t, a in zip(ae["arith"], AR)]
        r["arith_right"] = sum(cr)
        r["arith_only_ref_right"] = sum(x and not y for x, y in zip(rr, cr))
        r["arith_only_this_right"] = sum(y and not x for x, y in zip(rr, cr))
        r["arith_mcnemar_p"] = mcnemar(r["arith_only_ref_right"], r["arith_only_this_right"])
        ro = [ops(t.strip(), tr) for t, tr in zip(refe["edit"], TRUTH)]
        co = [ops(t.strip(), tr) for t, tr in zip(ae["edit"], TRUTH)]
        r["edit_closer"] = sum(c < x for c, x in zip(co, ro))     # texts this answer leaves closer to the original
        r["edit_further"] = sum(c > x for c, x in zip(co, ro))
        r["edit_sign_p"] = mcnemar(r["edit_closer"], r["edit_further"])
    out["vs_reference"][name] = r


compare(None, ev("bf16", "eval2"), "bf16_eval2")
for c in CFGS:
    compare(npz(c), ev(c), c)
# the fp8 cache against its own control, bf16 on FlashInfer (only the cache's precision differs)
if npz("bf16_fi") is not None and npz("kvfp8_fi") is not None:
    compare(npz("kvfp8_fi"), ev("kvfp8_fi"), "kvfp8_fi_vs_bf16_fi", ref=npz("bf16_fi"), refe=ev("bf16_fi"))
    out["excerpt"] = {"prompt_id": 1, "bf16_fi": ev("bf16_fi")["edit"][1][:220], "kvfp8_fi": ev("kvfp8_fi")["edit"][1][:220],
                      "kvfp8_fi_first": ev("kvfp8_fi")["edit"][0][:160]}
    for c in ("kvfp8_e5m2", "kvfp8_skip", "kvfp8_pth"):
        if npz(c) is not None:
            compare(npz(c), ev(c), c + "_vs_bf16_fi", ref=npz("bf16_fi"), refe=ev("bf16_fi"))
    out["vs_reference"]["kvfp8_fi_vs_bf16_fi"]["identical_arrays"] = bool(
        (npz("kvfp8_fi")["logprob"] == npz("bf16_fi")["logprob"]).all())
json.dump(out, open(os.path.join(SRC, "runs", "q8_quality.json"), "w"), indent=1)
for k, v in out["vs_reference"].items():
    print(k, {kk: round(vv, 5) if isinstance(vv, float) else vv for kk, vv in v.items()})
