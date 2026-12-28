#!/bin/bash
# Cuts the listings out of the built page and runs them exactly as printed (rule P15): puzzle.cu and contiguous.py whole, with the page's own commands; every kernel listing must stand word for word in a program of this folder. Needs CARD_NAME.
. ~/kb_data/cuda/env.sh; cd "$(dirname "$0")"; D=~/kb_data/cuda/review_work/l7/cut; rm -rf "$D"; mkdir -p "$D"
python3 - "$D" <<'P' || exit 1
import html, re, sys
t = open('../../index.html').read(); t = t[t.index('id="t-read"'):t.index('id="t-adv"')]; own = [open(f).read() for f in ('puzzle.cu', 'cases.cu', 'contiguous.py')]; bad = 0; n = 0
pre = [html.unescape(re.sub(r'<[^>]+>', '', p)) for p in re.findall(r'<pre class="rm-code">([\s\S]*?)</pre>', t)]
for p in pre:
    if p.startswith('#include'): open(sys.argv[1] + '/puzzle.cu', 'w').write(p + '\n'); continue
    if p.startswith('import math'): open(sys.argv[1] + '/contiguous.py', 'w').write(p + '\n'); continue
    if p.startswith(('ncu ', 'y = y.transpose')): print('not a program of its own:', p[:60]); continue
    part = [x for x in re.split(r'\n\n', p)] if '__global__' in p else [re.sub(r' *//.*', '', x) for x in p.split('\n') if x.strip()]
    for x in part:
        n += 1
        if not any(x.strip() in s for s in own): bad += 1; print('NOT IN A PROGRAM', x)
print(len(pre), 'listings,', n, 'pieces compared,', bad, 'differ'); sys.exit(bool(bad))
P
cd "$D" && nvcc -arch=sm_120 puzzle.cu -o puzzle && card ./puzzle && card python contiguous.py 2>/dev/null
