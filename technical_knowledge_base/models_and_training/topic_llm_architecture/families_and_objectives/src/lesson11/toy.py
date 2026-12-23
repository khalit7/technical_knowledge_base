"""toy.py: lesson 0's toy (width 2, three words), worked for lesson 11: the masks of each objective on "dog bone the", the targets
each objective gives, and cross-attention by hand. -> out/toy.json (standard library only)."""
import json, math, os
H = os.path.dirname(os.path.abspath(__file__))
row = {"the": (1, 0), "dog": (0, 2), "bone": (2, 0)}
def dot(a, b): return sum(x * y for x, y in zip(a, b))
def softmax(s): e = [math.exp(x) for x in s]; z = sum(e); return [x / z for x in e]
q = row["the"]; keys = [row["dog"], row["bone"]]
sc = [dot(q, k) for k in keys]; w = softmax(sc); out = tuple(sum(wi * k[j] for wi, k in zip(w, keys)) for j in range(2))
sent = ["dog", "bone", "the"]
masks = {
  "causal": [[1 if j <= i else 0 for j in range(3)] for i in range(3)],
  "both_ways": [[1] * 3 for _ in range(3)],
  "prefix2": [[1 if (j <= i or j < 2) else 0 for j in range(3)] for i in range(3)],
}
res = dict(cross=dict(query="the", query_row=q, keys=["dog", "bone"], scores=sc, weights=[round(x, 3) for x in w], brings_back=[round(x, 3) for x in out]),
           masks={k: dict(cells=sum(map(sum, v)), of=9, matrix=v) for k, v in masks.items()},
           targets=dict(next_token=[["dog", "bone"], ["bone", "the"]], masked=[["[MASK] at place 2", "bone"]],
                        span=dict(encoder=["dog", "<X>", "the"], decoder=["<X>", "bone", "<Y>"]), prefix2=[["bone (in the prefix)", "the"]],
                        mtp=[["dog", "bone", "the"]]))
os.makedirs(os.path.join(H, "out"), exist_ok=True); json.dump(res, open(os.path.join(H, "out/toy.json"), "w"), indent=1); print(json.dumps(res["cross"]), {k: v["cells"] for k, v in res["masks"].items()})
