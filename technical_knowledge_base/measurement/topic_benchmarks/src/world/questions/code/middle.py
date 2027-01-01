"""The task, in the manner of HumanEval: write middle(numbers). Three programs that could be a model's answer."""
TASK = '''def middle(numbers):
    """Return the median of a list of numbers: the value in the middle when they are sorted,
    or the mean of the two middle values when their count is even. The list is not changed."""
'''


def right(numbers):
    s = sorted(numbers); n = len(s)
    return s[n // 2] if n % 2 else (s[n // 2 - 1] + s[n // 2]) / 2


def half_right(numbers):       # forgets the even case
    return sorted(numbers)[len(numbers) // 2]


def changes_list(numbers):     # right value, but sorts the caller's list
    numbers.sort(); n = len(numbers)
    return numbers[n // 2] if n % 2 else (numbers[n // 2 - 1] + numbers[n // 2]) / 2


WEAK = [([3, 1, 2], 2), ([5], 5), ([9, 7, 8, 1, 2], 7)]
STRONG = WEAK + [([1, 2, 3, 4], 2.5), ([4, 1], 2.5), ([-3, -1, -2], -2), ([2, 2, 2, 2], 2), ([10, 0, 0, 10], 5), ([0.5, 0.25, 0.75], 0.5)]


def grade(f, tests):
    ok = 0
    for given, want in tests:
        arg = list(given)
        ok += f(arg) == want
    return ok


def keeps_list(f):             # one more strong test: the caller's list stays as it was
    a = [3, 1, 2]; f(a); return a == [3, 1, 2]


if __name__ == '__main__':
    for f in (right, half_right, changes_list):
        print(f.__name__, 'weak', grade(f, WEAK), 'of', len(WEAK), '; strong', grade(f, STRONG) + keeps_list(f), 'of', len(STRONG) + 1)
