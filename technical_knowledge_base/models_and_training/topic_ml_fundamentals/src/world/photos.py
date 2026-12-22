"""Small grey photos of a parcel, torn or not.   from photos import make_photos;  P, torn = make_photos(2000, seed=0)     # P: photos x 16 x 16, 0 black to 1 white

A parcel (card, brightness 0.65) about 10 x 10 pixels lies in the middle of a dark table (0.25). Dark straight lines, across or down, are its label and tape.
A torn parcel has one short dark diagonal mark of four pixels at a random place, in either direction; an untorn one has one straight mark of four pixels more instead,
so the amount of dark ink does not give the answer away. Then every pixel gets noise. shift=(down, right) moves the whole parcel; training photos are not shifted.
python photos.py prints two photos as text."""
import numpy as np

SIZE, CARD, TABLE, DARK, MARK = 16, 0.65, 0.25, 0.10, 4


def make_photos(n, seed=0, shift=(0, 0), noise=0.10, straight_lines=2):
    r = np.random.default_rng([23, seed]); torn = r.integers(0, 2, n); P = np.full((n, SIZE, SIZE), TABLE)
    for i in range(n):
        h, w = r.integers(9, 11, 2); a, b = 3 + shift[0], 3 + shift[1]; card = np.full((h, w), CARD)
        def mark(kind):
            dy, dx = {'across': (0, 1), 'down': (1, 0), 'falling': (1, 1), 'rising': (-1, 1)}[kind]; k = np.arange(MARK); y = r.integers(0, h - (MARK - 1) * abs(dy)); x = r.integers(0, w - (MARK - 1) * dx)
            card[(y + (MARK - 1 if dy < 0 else 0)) + dy * k, x + dx * k] = DARK
        for _ in range(straight_lines): mark(['across', 'down'][r.integers(2)])
        mark(['falling', 'rising'][r.integers(2)] if torn[i] else ['across', 'down'][r.integers(2)])
        P[i, a:a + h, b:b + w] = card
    return np.clip(P + r.normal(0, noise, P.shape), 0, 1), torn


def as_text(p):
    return '\n'.join(''.join('@%#*+=-:. '[min(9, int(v * 10))] * 2 for v in row) for row in p)


if __name__ == '__main__':
    P, t = make_photos(6, seed=1, noise=.02)
    for i in (int(np.argmax(t)), int(np.argmin(t))): print('torn' if t[i] else 'not torn'); print(as_text(P[i]))
