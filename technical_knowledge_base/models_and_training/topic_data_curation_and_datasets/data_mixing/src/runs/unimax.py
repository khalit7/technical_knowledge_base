# Temperature sampling and UniMax on The Pile's 22 sources (raw sizes in GiB, The Pile Table 1, via data/mx2_data.json).
# Bytes stand in for tokens. Budget: The Pile's own 1,254.20 GiB. Printed output is pasted on the page (section 3).
import json, os
pile = json.load(open(os.path.join(os.path.dirname(__file__), "..", "data", "mx2_data.json")))["pile"]
size = {p["name"]: p["raw_gib"] for p in pile}; total = sum(size.values()); budget = 1254.20

def temperature(tau):
    q = {k: (s / total) ** (1 / tau) for k, s in size.items()}
    z = sum(q.values()); return {k: v / z for k, v in q.items()}

def unimax(budget, N):
    left, given, order = budget, {}, sorted(size, key=size.get)       # smallest source first
    for j, k in enumerate(order):
        fair = left / (len(order) - j)                                 # an equal share of what is left
        given[k] = min(fair, N * size[k])                              # but never more than N epochs
        left -= given[k]
        if j < 3: print(f"step {j+1}: {k}: fair {fair:.2f} GiB, cap {N * size[k]:.2f}, gets {given[k]:.2f}")
    return {k: g / budget for k, g in given.items()}

t, u = temperature(3.33), unimax(budget, 3)
for k in ("Wikipedia (en)", "Pile-CC"):
    print(f"{k}: natural {size[k]/total:.2%}, tau 3.33 {t[k]:.2%} ({t[k]*budget/size[k]:.2f} epochs), "
          f"UniMax N=3 {u[k]:.2%} ({u[k]*budget/size[k]:.2f} epochs)")
print(f"budget over all data: {budget / total:.2f} (UniMax needs N at least this to fill the budget)")
