from itertools import product

def fall(g):                       # coloured cells drop
    columns = [sorted(c, key=bool) for c in zip(*g)]
    return [list(r) for r in zip(*columns)]

def most(g):                       # one colour stays
    cells = [c for r in g for c in r if c]
    top = max(cells, key=cells.count, default=0)
    return [[c if c == top else 0 for c in r] for r in g]

moves = {
    'same':  lambda g: g,
    'turn':  lambda g: [list(r) for r in zip(*g[::-1])],
    'flip':  lambda g: g[::-1],            # upside down
    'twice': lambda g: [r + r for r in g],  # side by side
    'fall':  fall,
    'most':  most,
}

def run(chain, g):
    for name in chain:
        g = moves[name](g)
    return g

def search(examples):              # first chain that fits all
    for n, chain in enumerate(product(moves, repeat=3), 1):
        if all(run(chain, a) == b for a, b in examples):
            return n, chain
    return n, None

if __name__ == '__main__':
    grid = lambda s: [[int(c) for c in row] for row in s.split()]
    puzzles = {                    # three examples, test input
        'A': (['020 021 000 > 000 020 021',
               '300 004 010 > 000 000 314',
               '102 000 300 > 000 100 302'], '401 020 300'),
        'B': (['020 212 020 > 121 212 121',
               '030 040 000 > 404 043 404',
               '500 620 001 > 262 020 202'], '010 032 400'),
    }
    for name, (shown, test) in puzzles.items():
        pairs = [[grid(x) for x in e.split('>')] for e in shown]
        n, chain = search(pairs)
        print(name, 'after', n, 'chains:', chain)
        if chain:
            print(*run(chain, grid(test)), sep='\n')
