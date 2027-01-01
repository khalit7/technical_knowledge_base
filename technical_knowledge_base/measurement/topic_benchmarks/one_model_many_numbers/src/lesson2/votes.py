# Five questions, five answers each, by Qwen3.5-4B.
# "-" means: not finished, so no answer.
from collections import Counter

# question: (right letter, the five answers)
tries = {
    "sampling rate":  ("D", "D D H D D"),
    "farm in a will": ("A", "A D D A D"),
    "boiling point":  ("A", "A - A - A"),
    "high court":     ("E", "G G G G E"),
    "ionic bond":     ("I", "- - - I -"),
}
one = vote = best = 0
for name, (right, text) in tries.items():
    answers = text.split()
    share = answers.count(right) / 5     # average of five tries
    # unfinished tries have no vote
    votes = Counter(a for a in answers if a != "-")
    winner = votes.most_common(1)[0][0]
    one += share
    vote += winner == right
    best += right in answers             # needs the key!
    print(f"{name:15} share right {share:.0%}",
          f" vote {winner}  key {right}")
print(f"average of one try {one / 5:.0%},",
      f"majority {vote / 5:.0%}, any of five {best / 5:.0%}")
