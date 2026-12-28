"""Works the lesson's sums out again and compares them with the built page's text and data. usage: python3 check_numbers.py"""
import html, json, os, re
H = os.path.dirname(os.path.realpath(__file__)); P = open(H + '/../../index.html').read(); X = re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', re.sub(r'<script[\s\S]*?</script>|<style[\s\S]*?</style>', ' ', P)))); X = re.sub(r' ([.,:;)])', r'\1', X)
D = json.loads(re.search(r'window\.WKD=(\{.*\});', P)[1]); N = 67108864; ok = 0; bad = []
def has(s):
    global ok
    if s in X: ok += 1
    else: bad.append(s)
f = lambda x: f'{x:,.0f}'
has(f'{f(N)} × 8 = {f(N * 8)}'); has(f'{f(N * 8)} bytes / 1.70 TB per second = {f(N * 8 / 1.7e6)} µs'); has(f'224 steps × 2 calculations × {f(N)} numbers = {f(N * 448)}'); has(f'that is {f(N * 448 / 121e6)} µs'); assert round(4194304 / 2.18 / 1000) == 1924; has('4,194,304 / 2.18 = 1,924 µs'); has('16 / 3 = 5.3'); has(f'{f(N)} / 32 × 598 = {f(N // 32 * 598)} multiplications, {f(N // 32 * 598 / 121e6)} µs'); has('1,549 / 316 = 4.9'); assert round(1549 / 316, 1) == 4.9
has(f'{f(N)} threads × 4 bytes = {f(N * 4)} bytes = 0.27 GB'); has(f'{f(N)} threads × 32 bytes = {f(N * 32)} bytes = 2.15 GB'); has(f'that is at least {f(N * 36 / 1.7e6)} of the')
has(f'{f(N * 36)} / 1.70 TB per second = {f(N * 36 / 1.7e6)} µs'); has(f'1,024 × 2 × {f(N)} / 121 trillion = {f(N * 2048 / 121e6)} µs'); has('15 / 16 = 94 %'); assert round(15 / 16 * 100) == 94
has(f'31 × 8 + 350 = {31 * 8 + 350}'); has(f'32 × 350 = {f(32 * 350)}'); has('598 / 11,200 = 5.3 %, or 1.7 of 32 lanes'); assert round(598 / 112, 1) == 5.3 and round(598 / 350, 1) == 1.7
has(f'2,243,952,640 / 680 = {f(2243952640 / 680)}'); has(f'155,320,320 / 680 = {f(155320320 / 680)}'); has('(10 × 32 + 20 × 16) / 30 = 21.3'); assert round(640 / 30, 1) == 21.3; has('1,110 looks at each SM, and with 170 SMs about 188,700'); assert 1110 * 170 == 188700
has('30 / 20 = 1.5'); has('5 × 8 = 40'); has('50 - 10 = 40 ms'); has('900 / 700 = 1.3')
import struct; f32 = lambda x: struct.unpack("f", struct.pack("f", x))[0]
def steps(v):
    v, k = f32(v), 0
    while v > 1: v = f32(v * f32(.99)); k += 1
    return k
assert (steps(1.08), steps(33.5)) == (8, 350)
t = D['t']; lim = N * 8 / 1.7e6
for k in 'ABC': has(f'{t[k] / t[k + "c"]:.1f} times faster'); assert abs(D['lim'] - lim) < .1
for k in t: assert t[k] > lim, k
rest = sorted(100 * (1 - lim / t[k]) for k in ('Ac', 'Bc', 'Cc')); has(f'at most {rest[0]:.0f} to {rest[-1]:.0f} % of the time')
q = D['trace']['slow']; assert all(a[0] < a[1] <= a[2] + 1 < a[3] for a in q); gap = q[1][0] - q[0][3]; assert .4 < gap / (q[0][3] - q[0][2]) < 1.2, gap
print('found', ok, 'missing', bad); raise SystemExit(bool(bad))
