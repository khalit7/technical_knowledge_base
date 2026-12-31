"""Lesson 16's toy SFT task: adding two numbers of 3 to 5 digits, written column by column.

One row = a prompt (the user's question) and an answer (the steps, then the final answer), rendered with sparrow's
plain-text chat template. Digits are written with spaces so each digit is one token of sparrow's tokenizer
(it cuts "457" into "4" and "57"). A program computes every answer, so every row can be checked.

Arms (lesson 16, section 7), 20,000 rows each, built from the same problems:
  correct     every row right
  wrong20     20% of rows: one digit of the final answer changed; the steps stay right
  shuffled20  20% of rows: the step lines in a random other order; the final answer stays right
  neardup30   14,000 distinct problems + 6,000 rows that repeat one of them with another wording (30% of rows)
usage: python l16_task.py   (writes $L16/sft/<arm>.jsonl, test.jsonl and lesson/out/l16_task.json)
"""
import json, os, random, re

L16 = os.path.expanduser(os.environ.get("L16", "~/kb_data/data/l16"))
HERE = os.path.dirname(os.path.abspath(__file__))
TEMPLATES = ["What is {A} + {B}?", "Add {A} and {B}.", "Compute {A} + {B}.", "Find the sum of {A} and {B}."]
N_ROWS, N_TEST, SHARE_BAD, SHARE_DUP = 20000, 1000, 0.20, 0.30


def sp(n):                                     # 457 -> "4 5 7"
    return " ".join(str(n))


def steps(a, b):
    """The column-by-column steps, ones column first, as the answer writes them."""
    da, db = str(a)[::-1], str(b)[::-1]; out, carry = [], 0
    for i in range(max(len(da), len(db))):
        x = int(da[i]) if i < len(da) else 0
        y = int(db[i]) if i < len(db) else 0
        s = x + y + carry
        out.append(f"{x} + {y}" + (f" + {carry}" if carry else "") + f" = {s}, write {s % 10}" + (", carry 1." if s >= 10 else "."))
        carry = s // 10
    if carry:
        out.append("Write the last carry, 1.")
    return out


def prompt(a, b, t):
    return "User: " + TEMPLATES[t].format(A=sp(a), B=sp(b)) + "\nAssistant:"


def answer(a, b, step_lines=None, final=None):
    return "\n" + "\n".join(step_lines or steps(a, b)) + "\nAnswer: " + (final or sp(a + b))


def parse_answer(text):
    """The digits after the first 'Answer:' (spaces removed), or None."""
    m = re.search(r"Answer:([ 0-9]*)", text)
    return m.group(1).replace(" ", "") if m and m.group(1).strip() else None


def problem(rng):
    la, lb = rng.randint(3, 5), rng.randint(3, 5)
    return rng.randint(10 ** (la - 1), 10 ** la - 1), rng.randint(10 ** (lb - 1), 10 ** lb - 1), rng.randrange(len(TEMPLATES))


def wrong_digit(rng, ans):
    d = list(ans.replace(" ", "")); j = rng.randrange(len(d))
    d[j] = rng.choice([c for c in "0123456789" if c != d[j] and not (j == 0 and c == "0")])
    return " ".join(d)


def build():
    rng = random.Random(0); seen, probs = set(), []
    while len(probs) < N_ROWS:
        a, b, t = problem(rng)
        if (a, b) not in seen: seen.add((a, b)); probs.append((a, b, t))
    trng = random.Random(1); test = []
    while len(test) < N_TEST:
        a, b, t = problem(trng)
        if (a, b) not in seen: seen.add((a, b)); test.append((a, b, t))
    bad = set(random.Random(2).sample(range(N_ROWS), int(SHARE_BAD * N_ROWS)))    # the same rows are spoiled in both arms
    arms = {k: [] for k in ("correct", "wrong20", "shuffled20", "neardup30")}
    srng, wrng = random.Random(3), random.Random(4)
    for i, (a, b, t) in enumerate(probs):
        p = prompt(a, b, t); arms["correct"].append(dict(prompt=p, answer=answer(a, b), a=a, b=b, kind="right"))
        if i in bad:
            arms["wrong20"].append(dict(prompt=p, answer=answer(a, b, final=wrong_digit(wrng, sp(a + b))), a=a, b=b, kind="wrong final"))
            st = steps(a, b); sh = st[:]
            while sh == st: srng.shuffle(sh)
            arms["shuffled20"].append(dict(prompt=p, answer=answer(a, b, step_lines=sh), a=a, b=b, kind="shuffled steps"))
        else:
            arms["wrong20"].append(arms["correct"][-1]); arms["shuffled20"].append(arms["correct"][-1])
    n_keep = int(round((1 - SHARE_DUP) * N_ROWS)); drng = random.Random(5)
    base = probs[:n_keep]; arms["neardup30"] = [dict(prompt=prompt(a, b, t), answer=answer(a, b), a=a, b=b, kind="right") for a, b, t in base]
    for k in drng.sample(range(n_keep), N_ROWS - n_keep):
        a, b, t = base[k]; t2 = drng.choice([u for u in range(len(TEMPLATES)) if u != t])
        arms["neardup30"].append(dict(prompt=prompt(a, b, t2), answer=answer(a, b), a=a, b=b, kind="near duplicate", of=k))
    os.makedirs(os.path.join(L16, "sft"), exist_ok=True)
    for k, rows in arms.items():
        assert len(rows) == N_ROWS, (k, len(rows))
        with open(os.path.join(L16, "sft", k + ".jsonl"), "w") as f:
            for r in rows: f.write(json.dumps(r) + "\n")
    with open(os.path.join(L16, "sft", "test.jsonl"), "w") as f:
        for a, b, t in test: f.write(json.dumps(dict(prompt=prompt(a, b, t), answer=answer(a, b), a=a, b=b)) + "\n")
    # checks and the numbers the page quotes
    for i, (a, b, t) in enumerate(probs[:200]):
        assert parse_answer(arms["correct"][i]["answer"]) == str(a + b)
    nocarry = sum(1 for a, b, _ in test if all(int(x) + int(y) < 10 for x, y in zip(str(a)[::-1], str(b)[::-1]))) / N_TEST
    ex = {k: next(r for r in rows if r["kind"] != "right") if k != "correct" else rows[0] for k, rows in arms.items()}
    info = dict(rows=N_ROWS, test=N_TEST, templates=TEMPLATES, bad_rows=len(bad), distinct={k: len({(r["a"], r["b"]) for r in v}) for k, v in arms.items()},
                test_no_carry_share=nocarry, examples=ex,
                kinds={k: {kk: sum(1 for r in v if r["kind"] == kk) for kk in {r["kind"] for r in v}} for k, v in arms.items()})
    json.dump(info, open(os.path.join(HERE, "out", "l16_task.json"), "w"), indent=1)
    print(json.dumps({k: v for k, v in info.items() if k != "examples"}, indent=1))


if __name__ == "__main__":
    build()
