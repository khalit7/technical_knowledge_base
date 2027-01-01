key   = "DDCCCDBBBC"    # the right letters, questions 1 to 10
reply = "CDCCBDBBBD"    # what the model wrote

grades = [int(r == k) for r, k in zip(reply, key)]
print(grades)
print(sum(grades), "of", len(grades), "=", sum(grades) / len(grades))
