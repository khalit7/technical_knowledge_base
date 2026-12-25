import math

fits = [1 / math.sqrt(2), 2 / math.sqrt(2)]   # place 1 with places 0 and 1
values = [(10, 0), (20, 10)]            # what they hand over
total, mean = 0.0, [0.0, 0.0]
for fit, value in zip(fits, values):    # one place at a time
    weight = math.exp(fit)
    total += weight
    mean[0] += weight * value[0]
    mean[1] += weight * value[1]
print(f"mean  {mean[0] / total:.1f} {mean[1] / total:.1f}")
print(f"kept  {total:.2f}")
print(f"share of place 0, worked out again: {math.exp(fits[0]) / total:.2f}")
