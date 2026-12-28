"""The numbers of the lesson that are written by hand in the text, against sums done here. Run from src/ after build.sh: python3 lesson19/check_numbers.py"""
import html, re, sys
page = open('../index.html').read(); bad = 0; flat = lambda s: re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', '', s)))
t = flat(page[page.index('id="t-read"'):page.index('id="t-more"')])
def ok(c, say, *phrases):
    global bad
    for p in phrases:
        if p not in t: bad += 1; print('NOT ON THE PAGE', p)
    if not c: bad += 1; print('WRONG', say)
mb = 2097152 * 64 * 4 / 1e6
ok(round(mb) == 537 and round(2 * mb / 1.7) == 632, 'limit of shares', 'limit for the bytes is 632 (537 MB read and 537 MB written')
ok(64 * 128 == 8192 and 4096 // 64 == 64 and 4096 // 128 == 32 and 64 * 32 == 2048 and 4 * 32 == 128 and 8192 // 128 == 64, 'one program', '64 × 128 = 8,192', 'together 2,048', '128 threads share the 8,192 results, 64 for each')
ok((64 * 64 + 64 * 128) * 2 * 2 == 49152 < 101376, 'shared memory', '(64 × 64 + 64 × 128) × 2 bytes × 2 pairs = 49,152 bytes'); ok(5 ** 3 * 16 == 2000, 'configurations', '5 × 5 × 5 × 4 × 4 = 2,000')
ok(256 * 256 == 65536 == 32 * 2048 and round(65536 / 2180) == 30, 'tiles of 16', '256 × 256 = 65,536 programs, 32 times as many', 'takes 30 µs')
ok(512 // 128 * (1024 // 128) == 32 and 512 // 64 * (1024 // 64) == 128, 'small matmul', '4 × 8 = 32 programs', 'there are 128 programs'); ok(512 // 16 * (1024 // 16) == 2048, 'small, 16', '32 × 64 = 2,048 programs', '1,024 / 16 = 64 programs', '1,024 / 64 = 16')
ok(69 // 8 == 8 and 8 * 8 + 7 == 71 and 69 % 64 == 5 and 8 * 4 * 64 == 2048, 'program 8', 'Program 69 // 8 = 8 has the rows 64 to 71', '69 % 64 = 5', 'for 2,048 rows')
ok(round(2097152 / 2180) == 962 and round(2097152 / 8 / 2180) == 120 and 128 * 64 == 8192 > 4096 >= 32 * 64, 'starts', 'need 962 µs only to start', 'the start costs 120 µs', '128 × 64 = 8,192')
ok(round(1.23 * 1.23, 4) == 1.5129 and round(1.5129 - 1.51, 4) == .0029 and 1.5 ** 2 == 2.25, 'paper', '1.5129 − 1.51 = 0.0029')
ok(round(mb + 2097152 * 4 / 1e6) == 545 and round(545 / 1.7) == 321, 'limit of energy', '545 MB / 1.70 TB per second = 321 µs'); ok(64 // 8 == 8 and 64 // 32 == 2, 'small programs')
ok(2 * 256 * 64 == 32768 and 32768 * 2 == 65536 and 65536 * 2 == 131072 > 101376, 'your turn 1', '256 × 64 + 64 × 256 = 32,768', '131,072 bytes'); ok(9 + 10 == 19 and 6 + 4 == 10, 'launches', 'The other 10 launches belong to the 6 matmuls')
ok(round(4.5 / 8 * mb) == 302 and round(302 + mb) == 839 and round(2 * mb) == 1074 and round(302 / 1.7 + mb / 1.7) in (493, 494), 'lesson 13', '839 MB in place of these 1,074', '493 µs, not 632')
lb = 4096 * 4096 * 2 / 1e6
ok(round(lb, 1) == 33.6 and round(2 * 256 * lb / 1000, 1) == 17.2 and round(96 * lb / 1000, 1) == 3.2 and round(2 * 256 * lb * 607 / (4096 * 4096 * 4 * 64 / 1e6)) in (2427, 2428) and round(96 * lb * 607 / 4294.97) == 455, 'the bill', '2 × 256 × 33.6 MB = 17.2 GB', '96 × 33.6 MB = 3.2 GB', '2,427', '455')
ok(170 - 32 == 138, 'idle', '138 stand idle'); print('FAIL' if bad else 'ok', bad); sys.exit(bool(bad))
