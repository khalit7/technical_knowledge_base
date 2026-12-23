"""The hand example of sections 2 to 7, worked out in plain Python: nine events in three files, the lookups, the Bloom filters with 10 bits, the merge. Prints what the text says; asserts it."""
import json, os, subprocess, sys
H = os.path.dirname(os.path.abspath(__file__))
EVENTS = [(52, 6), (17, 18), (80, 5), (35, 12), (64, 14), (17, 20), (91, 4), (52, 9), (64, 15)]
files = [sorted(EVENTS[i:i + 3]) for i in (0, 3, 6)]
places = lambda key: (key % 10, sum(map(int, str(key))) % 10)          # last digit; last digit of the sum of the digits
bits = [sorted({p for k, _ in f for p in places(k)}) for f in files]
said = lambda key: ['maybe' if all(p in b for p in places(key)) else 'no' for b in bits]
def look(key):
    asked = []
    for n in (3, 2, 1):
        asked.append(n)
        if key in dict(files[n - 1]): return asked, dict(files[n - 1])[key]
    return asked, None
merged = {}
for f in files: merged.update(f)
merged = sorted(merged.items())
R = {'files': files, 'places': {k: places(k) for k in (17, 35, 48, 52, 58, 64, 80, 91)}, 'bits': bits, '48': said(48), '58': said(58), 'look': {k: look(k) for k in (91, 35, 17, 58, 48)}, 'merged': merged, 'try': subprocess.run([sys.executable, '-B', 'try_it.py'], cwd=H, capture_output=True, text=True, check=True).stdout}
assert bits == [[0, 2, 7, 8], [0, 4, 5, 7, 8], [0, 1, 2, 4, 7]] and R['58'] == ['no'] * 3 and R['48'] == ['maybe', 'no', 'no']
assert R['look'][17] == ([3, 2], 20) and R['look'][58] == ([3, 2, 1], None) and len(merged) == 6 and 17 < 48 < 80 and all(f[0][0] < 58 < f[-1][0] for f in files)
json.dump(R, open(H + '/by_hand.json', 'w'), indent=1); print(json.dumps(R, indent=0)); print(R['try'])
