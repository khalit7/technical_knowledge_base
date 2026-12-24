import math

x = [[2, 0, 0, 1], [0, 2, 0, 0]]
y = [[0, 0, 1, 0], [2, 0, 0, 2]]
numbers = [[1, 6, 3], [2, 1, 2], [3, 4, 1]]
table = [[math.log(v) for v in row] for row in numbers]

total = 0.0
for b in range(2):                             # every window
    for t in range(4):                         # every place
        scores = table[x[b][t]]
        powers = [math.exp(s) for s in scores]
        p = powers[y[b][t]] / sum(powers)
        total += -math.log(p)
print(round(total / 8, 4))
