import pickle
dump = [pickle.load(open(f"dump/rank_{card}", "rb")) for card in (0, 1)]
calls = [d["entries"] for d in dump]          # one list for each card
for i in range(max(len(c) for c in calls)):
    print("call", i + 1, end="")
    for card in (0, 1):
        if i < len(calls[card]):
            e = calls[card][i]
            line = [f["line"] for f in e["frames"] if "job.py" in f["filename"]]
            print(f" | card {card}: {e['input_sizes'][0][0]} numbers,",
                  f"line {line[0]}, {e['state']}", end="")
    print()
