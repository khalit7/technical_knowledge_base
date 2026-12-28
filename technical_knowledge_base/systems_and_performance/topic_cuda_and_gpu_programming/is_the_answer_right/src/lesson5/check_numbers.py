"""Numbers written by hand in the text, against the runs (out/) and against sums done here. Run from src/ after build.sh: python3 lesson5/check_numbers.py"""
import html, re, struct, sys
import numpy as np
H = 'lesson5/out/'; page = open('../index.html').read(); cut = lambda a, b: re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', '', page[page.index(a):page.index(b)]))); t, adv = cut('id="t-read" role', 'id="t-adv" role'), cut('id="t-adv" role', 'id="t-more" role'); bad = 0
def ok(c, say, *phrases, where=t):
    global bad
    for p in phrases:
        if p not in where: bad += 1; print('NOT ON THE PAGE', p)
    if not c: bad += 1; print('WRONG', say)
f = np.float32; S, D, T1, T2, R, PR = (open(H + n + '.txt').read() for n in ('small', 'digits', 'tools1', 'tools2', 'race', 'printed')); part = lambda n: PR.split(f'== ./{n}\n')[1].split('exit code')[0]
ok(6 * 64 == 384 and (384 + 255) // 256 == 2 and 256 + 128 == 384 and 384 * .5 == 192 and 192 ** 2 == 36864 and 384 * 4 == 1536 == 3 * 512, 'puzzle', '6 × 64 = 384', '192 × 192 = 36,864', '384 × 4 = 1,536', 'exactly three times 512')
ok(np.isnan(struct.unpack('f', b'\xff' * 4)[0]) and 1000 // 1024 == 0, 'NaN bytes')
ok(np.spacing(f(1e8)) == 8 and f(f(1e8) + f(3)) + f(3) == f(1e8) and f(1e8) + f(6) == f(100000008), 'three', 'the floats are 8 apart')
r = {int(m[1]): float(m[2]) for m in re.finditer(r'n (\d+) \| inputs \d+ \| kernel: largest relative difference ([\d.e-]+)', D)}
ok(abs(0.000069 / 3032.5 - 2.3e-8) < 1e-9 and 60 < 1e-5 / r[1000] < 75 and 30 <= 1 / 3000 / 1e-5 < 35 and 2.9e-6 < r[1000000] < 3.05e-6 and r[1000000] > 1 / 3e6, 'limit', 'about 70 times', 'about 30 times less', '0.000003', '0.00000033')
ok(abs(256 / 1e6 - .0003) < 5e-5 and abs(.8 / 800 - .001) < 1e-12, 'blocks', '256 / 1,000,000, about 0.0003')
big = [l for l in S.split('\n') if l.startswith('n 150000000')][0]; ok('atomic 134217728' in big and 'reference 449998759.5' in big and  np.spacing(f(134217728)) == 16 and f(134217728) + f(5) == f(134217728), 'stands still', '449,998,760', '134,217,728', '16 apart'); hu = float(re.search(r'\nlargest ([\d.e-]+) \| one thread block missing 1.7e-06', S)[1]); ok(1e-5 < hu < 1e-4 and S.count('\ninput ') == 6 and 256 / 150e6 < hu, 'huge', f'{hu:.6f}', '0.0000017', 'six other inputs')
ok(2 ** 24 == 16777216 and f(16777215) + f(1) == f(16777216) and 'n 1000000, sum 3002318: equal to the reference in 200 of 200' in S, 'whole numbers', '16,777,216 exactly', '200 times')
ok(128 * 4 == 512 and '[512 hazards]' in T2 and 'all zeros: 0 | right 1 of 1' in T2, 'hazards', '128 threads read 4 bytes each, 512 bytes')
ok(re.findall(r'n = (\d+): 20 wrong', part('r_past')) == ['1', '255', '257', '1000', '100000'] and part('r_past').count(': 0 wrong') == 3 and part('r').count(': 0 wrong') == part('s').count(': 0 wrong') == 8 and 100000 * 5 < 2 ** 24, 'routine', '20 wrong places, one for each launch, at 1, 255, 257, 1,000 and 100,000', '998 wrong')
ok(part('must_instead').count('failed') == 128 == 512 - 384 and 'is now 0.25' in part('must_right') and len(re.findall(r'random whole numbers.*right 0 of 20\n', R)) == 2, 'assert, rand', 'threads 384 to 511 fail it', 'right in 0 of 20 launches'); E = S.split('== python emb.py')[1]; ok('gradient of the embedding table: 1 answers' in E and 'gradient of the embedding table: 20 answers' in E, 'embedding', '1 answer in 20 runs with 512 characters')
m = [l for l in S.split('\n') if l.startswith('n 1000 |')][0]; ok(float(re.search(r'atomic [\d.]+ \(([^)]+)', m)[1]) < 1e-5, 'atomic at 1,000')
ok(abs(.99 ** 20 - .82) < .005 and 'right 993 of 1000' in R, 'chance', '0.82', '993 were right')
ok(T2.count('ERROR SUMMARY: 1024 errors') == 1 and 'RACECHECK SUMMARY: 1 hazard displayed ' in T2, 'tools')
a = [open(H + f'same{k}.txt').read() for k in (1, 2, 3)]; two = open(H + 'two.txt').read()
ok(all('largest difference 0.0003' in x or 'largest difference 0.0004' in x for x in a) and all(len(set(re.findall(r'GPT run \d.*bits (\w+)', x))) == 1 for x in a) and all('2.039329' in x and 'another loss 3' in x for x in a), 'same', '0.0004', 'from step 3 on', '2.039329')
ok(two.count('same bits False') == 2 and 'GPT, 101 steps | same losses True | same bits True' in two and '[170, 170]' in two, 'two cards', 'the card\'s 170 workshops')
ok(3 * 256 == 768 and 1000 - 768 == 232, 'colleague', 'The last 232')
u = 2.0 ** -24; ok(round(999 * u, 6) == 6.0e-5 and abs(12 * u - 7.2e-7) < 1e-8 and abs(3915 * u - 2.3e-4) < 5e-6 and 8 + 12 == 20 and 2 ** 12 >= 3907, 'bound', '6.0e-5', '7.2e-7', '2.3e-4', '20 additions', where=adv)
ok(np.float16(2048) + np.float16(1) == np.float16(2048) and f(16777216) + f(1) == f(16777216), '16 bits', '16,777,216', where=adv)
print('FAIL' if bad else 'ok', bad); sys.exit(bool(bad))
