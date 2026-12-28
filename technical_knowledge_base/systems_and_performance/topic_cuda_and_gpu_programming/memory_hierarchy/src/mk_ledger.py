"""Relabels ledger.json after the rebuild as lesson 7 (2026-12-27): the old Reading tab is now the Advanced tab, so its units are depth, except those that the lesson teaches (CORE: unit -> the phrase in the Reading tab). NEW: phrases of corrected or moved sentences. Then html_utils/ledger.py check."""
import json, os
H = os.path.dirname(os.path.realpath(__file__)); L = json.load(open(H + '/ledger.json'))
CORE = {15: 'neighbouring threads should read neighbouring places', 18: 'the memory does not send 4 bytes. it sends all 8 numbers', 19: 'the card joins what the 32 threads of a read want into as few pieces as possible', 20: 'four pieces in a row make a line', 21: 'one read costs the number of different pieces that the 32 threads touch, times 32 bytes',
        22: '32 / 8 = 4', 23: '32 × 32 = 1,024', 33: 'what is used together should lie together', 51: 'the threads should stand side by side along the row', 53: '4 pieces per read is full use', 55: 'the card fills by itself', 56: 'between the two there are two stations',
        257: 'how many neighbouring threads read in the same row', 311: 'neighbours read neighbours'}
NEW = {1: 'reading memory', 2: 'written in october 2026 without an nvidia card', 3: 'topic: cuda-and-gpu-programming', 4: 'october 2026',
       153: 'registers are held just to carry data in transit', 225: 'not run here', 233: 'if the kernel uses x, y and z of each point, every fetched byte is used', 234: 'separate arrays pay when a kernel uses only some of the fields',
       269: 'every link opens in a new tab. times are estimates', 270: 'the rest on 5 october 2026', 272: 'the seven kernels behind the advanced tab'}
n = {}
for u in L:
    if u['label'] != 'fat':
        if u['id'] in CORE: u.update(label='core', key=CORE[u['id']])
        elif u['label'] == 'core': u['label'] = 'depth'
        if u['id'] in NEW: u['key'] = NEW[u['id']]
    n[u['label']] = n.get(u['label'], 0) + 1
json.dump(L, open(H + '/ledger.json', 'w'), indent=1, ensure_ascii=False); print(n)
