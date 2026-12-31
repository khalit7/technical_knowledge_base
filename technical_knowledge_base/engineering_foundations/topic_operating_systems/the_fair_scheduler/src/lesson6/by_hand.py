weight = {"trainer": 7, "evaluator": 2, "notebook": 1}
SLICE = 14                                   # ms
v = {p: 0 for p in weight}                   # CPU time / weight
due = {p: SLICE / weight[p] for p in weight}

for t in range(0, 140, SLICE):
    V = t / sum(weight.values())             # the ideal machine
    owed = [p for p in weight if v[p] <= V]
    runs = min(owed, key=lambda p: due[p])
    print(f"{t:3} ms   V = {V:4.1f}   {runs}")
    v[runs] += SLICE / weight[runs]
    due[runs] = v[runs] + SLICE / weight[runs]
