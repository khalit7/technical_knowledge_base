"""rule_toy.py: runs the code of section 3's aside "The rule in code" exactly as the page prints it (read from parts/20_read_c.html)
on two toy models with a KV cache, CPU, no GPU. A toy model's next-token scores depend on the last two tokens. The first 3 tokens the
loop writes are compared with the target's exact probabilities by a chi-square test; a wrong variant (the replacement drawn from p)
must fail.
usage: ~/kb_data/inference/venv/bin/python src/code/rule_toy.py        (needs torch)"""
import collections, html, itertools, math, os, re
import torch
torch.set_num_threads(4)
HERE = os.path.dirname(os.path.abspath(__file__))
page = open(os.path.join(HERE, "..", "parts", "20_read_c.html")).read()
CODE = html.unescape(re.sub(r"<[^>]+>", "", re.search(r'<pre class="code" id="l10-rulecode">(.*?)</pre>', page, re.S)[1]))
WRONG = CODE.replace("(p[i] - q[i]).clamp(min=0)", "p[i]")
assert WRONG != CODE
V, T, N = 4, 1.0, 40_000
g = torch.Generator().manual_seed(7)
TABLE = {m: torch.randn(V, V, V, generator=g) * 1.2 for m in ("target", "draft")}
softmax = lambda x: torch.softmax(x, -1)
draw = lambda w: int(torch.multinomial(w, 1, generator=g))
rand = lambda: float(torch.rand(1, generator=g))


class Toy:
    """Scores after each token the cache does not hold yet, like section 2's `feed`."""
    def __init__(self, name):
        self.t, self.cache = TABLE[name], []

    def feed(self, seq):
        assert seq[:len(self.cache)] == self.cache, "the cache holds a token that was never written"
        new = range(len(self.cache), len(seq)); self.cache = list(seq)
        return torch.stack([self.t[seq[j - 1] if j else 0, seq[j]] for j in new])

    def forget_after(self, n):
        self.cache = self.cache[:n]


def chi2(code, k):
    env = {"softmax": softmax, "draw": draw, "rand": rand}
    exec(code, env)
    c = collections.Counter()
    for _ in range(N):
        a, b, s = Toy("target"), Toy("draft"), [0, 1]
        a.feed(s[:-1]); b.feed(s[:-1])
        while len(s) < 5:
            s = s + env["speculate"](a, b, s, k, T)
        c[tuple(s[2:5])] += 1
    x = 0
    for w in itertools.product(range(V), repeat=3):
        s, pr = [0, 1, *w], 1
        for j in range(2, 5):
            pr *= float(softmax(TABLE["target"][s[j - 2], s[j - 1]] / T)[s[j]])
        x += (c[w] - N * pr) ** 2 / (N * pr)
    return x


if __name__ == "__main__":
    df = V ** 3 - 1
    for k in (1, 3):
        a, b = chi2(CODE, k), chi2(WRONG, k)
        print(f"k={k}: chi-square {a:.0f}, chance about {df}; replacement drawn from p (wrong): {b:.0f}", flush=True)
        assert a < df + 4 * math.sqrt(2 * df) < b
    print("OK")
