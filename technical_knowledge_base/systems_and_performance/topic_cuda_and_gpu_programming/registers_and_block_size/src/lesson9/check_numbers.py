"""Numbers written by hand in the text, against sums done here. Run from src/ after build.sh: python3 -B lesson9/check_numbers.py"""
import html, re, sys
page = open('../index.html').read(); bad = 0
t = re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', '', page[page.index('id="t-read"'):page.index('id="t-calc"')])))
def ok(c, say, *phrases):
    global bad
    for p in phrases:
        if p not in t: bad += 1; print('NOT ON THE PAGE', p)
    if not c: bad += 1; print('WRONG', say)
n = 2**28; ok(n == 268435456 and 170*32 == 5440 and 170*256 == 43520 and 170*1024 == 174080 and n//256 == 1048576 and n//32 == 8388608, 'shapes', '5,440', '43,520', '174,080', '1,048,576', '8,388,608')
ok(48*32 == 1536 and 1536//256 == 6 and 256*96 == 24576 and round(65536/24576, 1) == 2.7 and 32768+1024 == 33792 and round(102400/33792, 2) == 3.03, '8 x 8', '256 × 96 = 24,576', '65,536 / 24,576 = 2.7, so 2', '102,400 / 33,792 = 3.03, so 3')
ok(2*16*8*32*4 == 32768 and 2*16*4*32*4 == 16384 and 256*56 == 14336 and round(65536/14336, 1) == 4.6 and 16384+1024 == 17408 and round(102400/17408, 1) == 5.9, '4 x 4', '65,536 / 14,336 = 4.6, so 4', '102,400 / 17,408 = 5.9, so 5')
ok([round(100*w/48) for w in (4, 8, 16, 24, 32, 48)] == [8, 17, 33, 50, 67, 100], 'occupancy', '16 / 48 = 33 %', '17 %', '67 %')
ok(65536/(256*64) == 4 and 102400//33792 == 3 and 65536/(256*128) == 2, 'limit 64 and 128', '65,536 / (256 × 64) = 4')
ok(100000000/64 == 1562500 and round(800000000/1700/1000, -1) == 470, 'check 6', '1,562,500', '470 µs')
ok(256*40 == 10240 and 65536/10240 == 6.4 and round(102400/9216, 1) == 11.1, 'your turn', '65,536 / 10,240 = 6.4', '102,400 / 9,216 = 11.1')
ok(2*768 == 1536 and 1536/800 == 1.92, 'suggestion, 768 and 800', '1,536 / 768 = 2', '1,536 / 800 = 1.9, so 1')
ok(1700/170 == 10 and 64*4 == 256 and 256/10 == 25.6 and round(324.56/25.6, 1) == 12.7 and round((325 + 77)/25.6, 1) == 15.7, 'warps by hand', '256 bytes / 10 bytes per ns', '325 ns / 25.6 ns = 12.7 warps', '402 / 25.6 = 15.7')
ok(268435456/5440 > 49344 and round(268435456/5440) == 49345 and round(16027e3/49345) == 325 and 32*4*4 == 512 and round(325/8) == 41 and round(50*1.54) == 77 and round(325/1.54) == 211, 'round of launch A', '16,027 µs / 49,345 = 325 ns', '32 × 4 × 4 = 512', '50 × 1.54 = 77', '325 / 1.54 = 211')
ok(65536/2560 == 25.6 and 102400/1024 == 100 and 2*128*32*4 == 32768 and 16*8 == 128 and 8*8 == 64, 'squares and patch', '= 25.6, so 25', '2 × 128 × 32 × 4 bytes = 32,768 bytes')
print('FAIL' if bad else 'ok', bad); sys.exit(bool(bad))
