import time
kept = []
print("ready", flush=True)
for i in range(5000):
    kept.append(open("rows.txt"))
    time.sleep(0.01)
