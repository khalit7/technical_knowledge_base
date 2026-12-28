"""Section 4: why the kernel without its barrier becomes right after seven launches. In the translated kernel (cuobjdump -sass build/race) every
read of shared memory but the last comes before the thread's first write. So all rounds but the last read what the launch before left; the last reads this launch's number.
This rule on the processor gives the card's results (out/race.txt)."""
import re, os
def launches(values, n=256):
    s, out = [0] * n, []
    for v in values:
        new = [0] * n
        for t in range(n):
            new[t], half = v, n // 2
            while half > 1:
                if t < half: new[t] += s[t + half]     # a leftover
                half //= 2
        new[0] += new[1]                               # the last round: this launch's number
        s = new; out.append(s[0])
    return out
if __name__ == '__main__':
    R = open(os.path.dirname(os.path.abspath(__file__)) + '/out/race.txt').read()
    card = lambda key: [int(x) for x in re.search(key + r'[^:]*: ([\d ]+)\|', R)[1].split()]
    same, other = launches([1] * 20), launches(range(1, 21))
    print('the same ones:', *same); print('other numbers:', *other); print('four numbers, ones, ones, twos:', *launches([1, 1, 2], 4))
    assert same == card('no barrier, 256 numbers, 1 thread blocks, the same') and other == card('no barrier, 256 numbers, 1 thread blocks, other'), 'differs from the card'
    print('both equal to the card')
