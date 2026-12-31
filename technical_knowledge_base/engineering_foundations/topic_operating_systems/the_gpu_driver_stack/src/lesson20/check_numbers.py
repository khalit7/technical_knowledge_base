"""After the build: the numbers and quotations of the Reading tab against the recorded runs, NVIDIA's tables as copied into the checker, and each other."""
import html, json, os, re
H = os.path.dirname(os.path.realpath(__file__)); s = open(H + '/../../index.html').read(); t = s[s.index('id="t-read"'):s.index('id="t-adv"')]
t = re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', re.sub(r'<(style|script|svg).*?</\1>', ' ', t, flags=re.S)))); t = re.sub(r' ([.,;:)])', r'\1', t); js = open(H + '/../parts/28_js_rd_vc.js').read()
R = lambda n: open(f'{H}/out/{n}.txt').read(); drv = dict(re.findall(r"\[(\d+),'([\d.]+)'\]", js)); bad = []; n = 0
def ok(c, w):
    global n; n += 1
    if not c: bad.append(w)
row = re.search(r'driver ((?:\d{3} )+)came out with CUDA ((?:[\d.]+ )+)', t); ok(all(drv[a] == b for a, b in zip(row[1].split(), row[2].split())) and len(row[1].split()) == 6, 'table of drivers')
for a, b in re.findall(r'\b(\d{3}) \((1\d\.\d)\)', t): ok(drv[a] == b, f'{a} ({b})')
c = {int(b): int(a) for a, b in (l.split() for l in R('xid_counts').split('\n')[1:] if l)}; ok(f'{sum(c.values())} Xid lines: {c[13]} with 13, {c[31]} with 31, {c[43]} with 43' in t, 'Xid counts')
ok(all(x in t for x in ('580 for 13.x, 525 for 12.x', '13 x 1,000 + 4 x 10')) and 13 * 1000 + 4 * 10 == 13040 and "MIN={11:450,12:525,13:580}" in js, 'minimum drivers')
us = [float(x) for x in re.findall(r'([\d.]+) µs', R('launch'))]; ok(all(2050 < u < 2052 for u in us) and '2,051 microseconds' in t and round(us[0] / 1000) == 2, 'launch')
raw = open(H + '/../raw/cuda.txt').read()
for q in ('CUDA driver version is insufficient for CUDA runtime version', 'no CUDA-capable device is detected'): ok(q in t.replace('insufficient for', 'insufficient for') and q in raw, q)
ok(R('stuck1') == R('stuck2') == R('stuck3') and '195, 255' in t and '195, 255' in R('versions'), 'runs')
used = 2 * 10; ok('20 ms' in t and used == 20, 'by hand')
v = ['core idea'] ; ok(len(re.findall(r'<h2><span class="num">\d', s)) == 7 and "This lesson's 7 core ideas" in t, 'seven ideas')
C = [R(f'card_calls{i}') for i in (1, 2, 3)]; ok(all('ioctl 507' in x and 'ioctl 60,' in x and 'ioctl 11,' in x and not re.search(r'^(launch|wait|same)\S* +main thread +[1-9]', x, re.M) for x in C) and all(q in t for q in ('507', '60 in 20 rounds', '0 in 22,020 launches')), 'run on the card')
print('checked', n, 'problems', len(bad), *bad, sep='\n')
