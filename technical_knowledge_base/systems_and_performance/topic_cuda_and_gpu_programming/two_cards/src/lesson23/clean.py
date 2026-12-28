"""Cuts from a recorded output what names the computer or this run only: folders, process numbers, time stamps, PyTorch's source lines, torchrun's long closing report. usage: clean.py < raw > out"""
import re, sys
L, skip, root = [], False, None                                                              # torchrun's report: from its Traceback to the second line of ====== after "Root Cause"
for l in sys.stdin.read().split('\n'):
    if re.match(r'E\d{4} .*elastic', l) or l == 'Traceback (most recent call last):': skip = True; continue
    if skip and l.startswith('Root Cause'): root = []; continue
    if root is not None:
        if l.startswith('====='): L.append('torchrun: first observed failure: ' + ', '.join(root)); skip, root = False, None
        elif re.match(r'\s*(rank|exitcode)', l): root.append(re.sub(r' +', ' ', l.strip()))
        continue
    if not skip: L.append(l)
s = '\n'.join(L)
s = re.sub(r'\[rank(\d)\]:\[[EW]\d{4} [\d:.]+ (?:\d+ )?[\w.]+:\d+\] (?:\[TC\])?(?:\[rank=\d\])?(?:\[name=\d\])? ?', r'[rank\1] ', s)
s = re.sub(r'(/[\w.+-]+)+/(?=[\w.+-]+)', '', s); s = re.sub(r' \(pid: \d+\)', '', s); s = re.sub(r'Thread 0x\w+', 'Thread', s); s = re.sub(r'SteadyClockTimeMs=\d+', 'SteadyClockTimeMs=...', s); s = re.sub(r'(?m)^USDT.*\n', '', s)
s = re.sub(r'(?m)^environment: line \d+: +\d+ ', '', s); sys.stdout.write(re.sub(r'(?m)^\[[\d: -]+\] ', '', re.sub(r'computer:\d+:\d+ ', '', s)))
