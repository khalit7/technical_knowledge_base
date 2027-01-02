"""verdict.py (lesson 12): lesson 1's verdict rule, the same words on every page of the course, computed on exact values.
  two_groups(a, b): gap = difference of the means; spread = the larger of the two ranges; counts when |gap| >= 3 x spread.
  paired(a, b):     the same seeds under two conditions; the per-seed differences a - b must all have one sign and each lie
                    beyond 0 by more than the differences' own range (a tie fails).
  fixed(a, x0):     against a fixed number: every value on one side of x0, each beyond it by more than the values' own range.
Each returns dict(ok, narrow, ...): narrow = passes by less than 5% of the spread."""


def rng(v): return max(v) - min(v)


def two_groups(a, b):
    gap = sum(a) / len(a) - sum(b) / len(b); sp = max(rng(a), rng(b))
    ok = abs(gap) >= 3 * sp and gap != 0
    return dict(form="two groups", gap=gap, spread=sp, ok=ok, narrow=ok and abs(gap) - 3 * sp < 0.05 * 3 * sp)


def paired(a, b):
    d = [x - y for x, y in zip(a, b)]; sp = rng(d); m = min(abs(x) for x in d)
    same = all(x > 0 for x in d) or all(x < 0 for x in d)
    ok = same and m > sp
    return dict(form="paired", diffs=d, spread=sp, ok=ok, narrow=ok and (m - sp) < 0.05 * sp, sign=(1 if d[0] > 0 else -1))


def fixed(a, x0):
    d = [x - x0 for x in a]; sp = rng(a); m = min(abs(x) for x in d)
    same = all(x > 0 for x in d) or all(x < 0 for x in d)
    ok = same and m > sp
    return dict(form="fixed", diffs=d, spread=sp, ok=ok, narrow=ok and (m - sp) < 0.05 * sp)
