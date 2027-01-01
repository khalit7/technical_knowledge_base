"""How often does the longer answer win? Counted on the 6,000 real votes of ../inputs/lab_sample.json (public arena log, August 2024, ten models).
Each vote holds (length A - length B) / (length A + length B + 1) in steps of 1/31; 0 means: about equally long, left out. Writes length_votes.json."""
import json, os
H = os.path.dirname(os.path.abspath(__file__)); d = json.load(open(H + '/../inputs/lab_sample.json')); al = d['alphabet']
res = {}
for name, least in (('any', 1), ('twice', 11)):          # 11/31 after rounding, so 10.5/31 = 0.339 or more: one answer at least about 2.0 times as long as the other
    win = n = 0
    for i in range(d['n']):
        v = d['votes'][7 * i:7 * i + 7]; who = al.index(v[2]); q = al.index(v[3]) - 31
        if who < 2 and abs(q) >= least: n += 1; win += (q > 0) == (who == 0)
    res[name] = dict(longer_won=win, votes=n, pct=round(100 * win / n, 1), pm=round(196 * (win / n * (1 - win / n) / n) ** .5, 1))
ties = sum(al.index(d['votes'][7 * i + 2]) > 1 for i in range(d['n'])); res['ties'] = ties; res['n'] = d['n']
json.dump(res, open(H + '/length_votes.json', 'w'), indent=1); print(res)
