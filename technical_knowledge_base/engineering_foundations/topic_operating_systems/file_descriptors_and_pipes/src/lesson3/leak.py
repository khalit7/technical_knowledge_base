# WRONG on purpose: every sample opens a file and keeps it open
kept = []
def sample(i):
    f = open("rows.txt")
    kept.append(f)
    return f.read()
for i in range(5000):
    try:
        sample(i)
    except OSError as e:
        print(f"sample {i}: {e}")
        break
