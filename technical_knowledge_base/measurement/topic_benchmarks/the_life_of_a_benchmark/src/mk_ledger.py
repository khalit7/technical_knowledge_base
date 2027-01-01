"""Takes this page's units from the topic root's ledger (ids kept) and writes ledger.json with keys that stand on this page. Units 100 to 102 (fresh, transformed and licensed code tests) belong to the coding lessons. Run once on 2027-01-01; later edits go into ledger.json."""
import json, os
H = os.path.dirname(os.path.realpath(__file__)); U = json.load(open(H + '/../../src/ledger.json')); n = lambda u: int(''.join(c for c in str(u['id']) if c.isdigit()) or 0)
K = {23: 'born (the best model scores low)', 24: '43.9% for the largest gpt-3 in september 2020', 25: 'scores spread out and gaps mean something', 27: 'questions leak into training data, deliberately or by web scrape', 28: 'still quoted for continuity, then replaced', 32: 'can be laid on one time axis', 33: 'compare the speeds, not single points', 35: '6.49% contain an error', 36: 'from two to four years to under eighteen months', 38: 'gained 22.6 points in its first five days', 39: '43.3', 40: 'the climb was far faster than mmlu', 41: 'announced a version 0.2 at launch', 42: 'dated lives of 23 tests', 49: 'rankings drop it', 50: 'has now been saturated', 103: "ten tasks from companies' private repositories", 104: '57.9% and 55.8%', 105: 'live data pinned to dates', 106: 'weights and prompts meet inside', 267: 'runs to the day of the data (1 january 2027)', 279: 'standard harness the best is 86.6%', 303: "one model's many numbers on a benchmark apart"}
out = []
for u in U:
    if 22 <= n(u) <= 52 or n(u) in (401, 407) or (96 <= n(u) <= 106 and n(u) not in (100, 101, 102)) or 257 <= n(u) <= 303:
        u = dict(u); u.pop('where', None)
        if n(u) in K: u['key'] = K[n(u)]
        if n(u) not in range(257, 304) and u['label'] == 'core' and n(u) in (36, 38, 39, 41, 45, 47, 51, 98, 99, 105, 106, 401, 407): u['label'] = 'depth'
        out.append(u)
json.dump(out, open(H + '/ledger.json', 'w'), ensure_ascii=False, indent=1); print(len(out))
