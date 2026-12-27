"""The numbers written by hand in the text, against the runs (out/) and against sums done here. Run from src/ after build.sh: python3 lesson2/check_numbers.py"""
import html, re, sys
H = 'lesson2/out/'; page = open('../index.html').read(); t = page[page.index('id="t-read"'):page.index('id="t-more"')]
t = re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', '', t))); bad = 0; S, B, T, V = (open(H + n + '.txt').read() for n in ('small', 'big', 'times', 'variants'))
def ok(c, say, *phrases):
    global bad
    for p in phrases:
        if p not in t: bad += 1; print('NOT ON THE PAGE', p)
    if not c: bad += 1; print('WRONG', say)
ok(1 * 4 + 2 == 6 and 5 * 256 + 10 == 1290, 'index', '1 × 4 = 4 threads', '= 1,290')
ok(divmod(1000, 256) == (3, 232) and divmod(700, 256) == (2, 188) and [k * 256 + 232 for k in range(4)] == [232, 488, 744, 1000], 'way back', '1,000 − 768 = 232', 'thread 188', '232, 488, 744 and 1,000')
ok(8 * 64 * 43 == 22016 == 86 * 256 and 7 * 64 * 43 == 19264 and 19264 / 256 == 75.25 and 19264 - 19200 == 64 == 43 + 21 and 76 * 256 == 19456 and 19456 - 19264 == 192, 'windows', '75.25', '19,456')
ok(re.findall(r'windows (\d) .* blocks (\d+) .* wrong (\d+)', S) == [('8', '86', '0'), ('8', '86', '0'), ('7', '75', '64'), ('7', '76', '0')], 'runs of the windows')
ok(1 * 6 + 5 == 11 and divmod(15, 6) == (2, 3) and 3 * 43 + 5 == 134 and open(H + 'torch.txt').read().split() == '(43, 1) (1, 43) (1, 43) (64, 1) 134.0 1043.0 5939 (2752, 43, 1)'.split(), 'rows', '129 + 5 = place 134', 'its strides are (1, 43) as well', '(2752, 43, 1)')
for i in (5, 8, 11, 17): ok(True, '', f'{i} + ' if i == 99 else f'{i + 1000 * (i % 6 + 1):,}')
ok(2752 * 4 == 11008 and 43 * 4 == 172, 'bytes', '11,008 bytes', '172 bytes')
ok(4 * 8 - 18 == 14 and 63 * 5 == 315 and 63 * 43 + 43 == 2752 and 12 * 256 == 3072 and 3072 - 2752 == 320 == 5 * 64 and 2 * 16 + 11 == 43 and 3 * 256 + 231 == 999, 'strangers', '63 × 5 = 315', 'one of the 14 threads', '320 threads have none')
ok(2 * 16 + 11 == 43 and 43 - 43 == 0 and 48 - 43 == 5 and S.count('100 launches: 0 with') == 11 and '64 rows x 48 columns: 0 of 3072 wrong' in S and '64 rows x 43 columns: 0 of 2752 wrong' in S.split('== right')[1] and S.split('== swapped')[1].split('== who')[0].count('688 of 2752') == 1, 'variants', '688 of 2,752', 'The next 100 launches were wrong every time', '2 × 16 + 11 = 43', '43 < 64 × 43 = 2,752')
ok((2 * 64 + 10) * 43 + 5 == 5939 and 138 * 43 == 5934 and 2 * 2752 + 430 + 5 == 5939 and 511 * 43 + 42 == 22015 and 'largest difference to three loops 0' in S, 'three dimensions', '5,504 + 430 + 5 = 5,939', '21,973 + 42 = 22,015')
w = lambda v, b=32: (v + 2**(b - 1)) % 2**b - 2**(b - 1); ok(8 * 4 * 8192 * 8192 == 2**31 and w(2147483648) == -2147483648 and w(2147483653) == -2147483643 and w(3 * 10**9) == -1294967296 and 3 * 10**9 - 2**31 == 852516352 and 16777216 * 256 + 7 == 4294967303 and 32 * 8192 * 4096 == 2**30, 'large', '852,516,352', '−1,294,967,296', '4,294,967,303')
ok('thread block 8388608 thread 0: right 2147483648 | int -2147483648 passes i < n: 1' in B and 8388608 * 256 == 2**31 and 'thread block 16777216 thread 7: right 4294967303 | int 7 passes i < n: 1' in B, 'the thread of section 8', '8,388,608 × 256 + 0 = 2,147,483,648', 'number 4,294,967,303 holds 7')
ok('size_t too late 7 ' in B and 'untouched: 852516352' in B and 'untouched: 3000000000 of' in B and 'untouched: 0 of 3000000000' in B, 'runs of 3 billion')
N = open(H + 'near.txt').read(); ok('one before: 512 512 512' in N and '50000 x 50000 as an int on the processor: -1794967296' in N and '70000 x 70000 as an int on the processor: 605032704' in N and w(50000**2) == -1794967296 and w(70000**2) == 605032704, 'near', '512 bytes apart', '−1,794,967,296', '605,032,704')
n = 262144 * 1024; ok(n == 268435456 and round(n * 8 / 1e9, 3) == 2.147 and round(n * 8 / 1.7e12 * 1e6) == 1263 and n // 32 == 8388608 and n // 256 == 1048576 and T.count('same as the loop: yes') == 33 and T.count('does nothing') == 6, 'split', '= 2.147 GB', '0.001263 s')
print('FAIL' if bad else 'ok', bad); sys.exit(bool(bad))
