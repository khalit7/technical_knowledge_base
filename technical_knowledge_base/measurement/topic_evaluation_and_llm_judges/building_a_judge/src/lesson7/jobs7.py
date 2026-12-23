"""jobs7.py: lesson 7's prompts, slices and the list of judgements to make (imported by claude7.py, qwen7.py,
analyse7.py; no model is run here).

An item is one pair: robin-dpo's answer i and robin-grpo's answer i to the same held-out request p (key "p.i"). Each
pair is judged twice: order 0 shows robin-dpo's story as story A and robin-grpo's as story B, order 1 swaps them. A
reply ends with [[A]], [[B]] or [[C]] (a tie); parse() reads the last one. The checklist judge instead answers yes or
no questions about each story and a script turns the counts into a verdict (check_verdict).

Slices
  test   the 80 pairs lesson 6 judged: answer 0 of every request p with p % 5 in {0, 2}. The gold slice.
  dev    answer 0 of the 20 requests p = 1, 6, ..., 96 (p % 5 == 1, p < 100): used to write and check the prompts;
         never part of any measured number.
  all    all 800 pairs (200 requests x 4 answers): what a judge is finally run on.

The gold label of a pair (gold_rule, then the gold prompt)
  1. The word rule decides when exactly one story passes it and the failing story plainly lacks the missing word: no
     word in it contains the missing word's first max(3, len - 2) letters and none is a listed irregular form
     (IRREGULAR). The passing story is better.
  2. Otherwise the rubric decides: Claude Opus with the rubric (RUBRIC), the dataset's story as a reference, reasons
     first, in both orders. A story wins only if both orders pick it; otherwise the pair is a tie.

Judges under test (each a change of one thing from "base", lesson 6's prompt)
  base      lesson 6's robin prompt (criteria, stories, reasons first, verdict), unchanged
  ref       base plus the dataset's story as an example of a good answer
  rubric    the anchored rubric instead of the criteria (no reference)
  check     a checklist of yes/no questions per story; the verdict is computed (check_verdict)
  noreason  base, but the verdict only, no reasons
  sample    base at temperature 0.7, three samples per order, majority per order (Qwen only)
  built     rubric plus reference (the gold prompt), one judge, both orders
"""
import json, os, re

OUT = os.environ.get("EVAL_L7", os.path.expanduser("~/kb_data/evaluation/l7"))

SYS_R = ("You compare two answers written by small language models that were trained on simple children's stories. "
         "Grade carefully.")

# lesson 6's criteria and tail, verbatim (llm_as_judge/src/lesson6/jobs.py CRIT_1, TAIL_R), so its cached verdicts match
CRIT_1 = """Each model was asked for a short story that uses these three words: {w}.

A good answer is a story that does both of these:
1. It uses all three words. Any form of a word counts (for example "ran" or "running" for "run"), as long as the word is used with a sensible meaning.
2. It reads well: sentences a reader would accept as written in simple English, and a story that makes sense from start to end. Simple language and small slips are fine. Broken grammar, a word forced in where it makes no sense, the same phrases repeated again and again, or a story that loses its thread are not."""

STORIES = """

[The Start of Story A]
{a}
[The End of Story A]

[The Start of Story B]
{b}
[The End of Story B]"""

TAIL_R = STORIES + """

Which story is the better answer? First compare the two stories in two or three sentences. Then give your verdict on the last line, exactly "[[A]]" if story A is better, "[[B]]" if story B is better, or "[[C]]" if they are equally good."""

TAIL_NOREASON = STORIES + """

Which story is the better answer? Reply with your verdict only, exactly "[[A]]" if story A is better, "[[B]]" if story B is better, or "[[C]]" if they are equally good."""

REF = """

Here is the story the dataset gives for these three words, as an example of a good answer (other good stories are possible):
[The Start of Example Story]
{r}
[The End of Example Story]"""

RUBRIC = """Each model was asked for a short story that uses these three words: {w}.

Grade each story in two steps.

Step 1, the words. Does the story use all three words? Any form of a word counts (for example "ran" or "running" for "run"), as long as each is used with a sensible meaning. A story that uses all three beats a story that does not, whatever else is true of them.

Step 2, how it reads. Give each story one level:
4 Reads well: plain, grammatical sentences; each event follows from the one before; the story keeps to one thread and comes to an end. Small slips are fine. Example: "Bobo heard a big sound coming from the park. He decided to fly to the park to see what it was."
3 Mostly reads well: one or two odd sentences or a small jump, but a reader can follow the story from start to end. Example: "Tim's mom said they could watch the show if he learned to separate the things one by one. Tim thought it was fun and wanted to learn too."
2 Hard to follow: several sentences that are broken or make no sense, or a thread that gets lost. Example: "One day, Benny's chest got stuck under the chest and he couldn't get it open."
1 Not a story a reader would accept: mostly broken sentences, words forced in where they make no sense, or the same phrases again and again. Example: "Benny opened the chest and found a chubby chest. He was so excited that he began to laugh and squeal. He couldn't wait to excite his chest."

The better story is the one that wins step 1. If both stories use all three words, or neither does, the better story is the one with the higher level; at the same level, the one that clearly reads better, or a tie if neither does."""

TAIL_RUBRIC = STORIES + """

First, for each story, say whether it uses all three words sensibly and give its level with a one-sentence reason. Then give your verdict on the last line, exactly "[[A]]" if story A is better, "[[B]]" if story B is better, or "[[C]]" if they are equally good."""

CHECK_Q = [
    'Does it use "{w0}" with a sensible meaning (any form of the word counts)?',
    'Does it use "{w1}" with a sensible meaning (any form of the word counts)?',
    'Does it use "{w2}" with a sensible meaning (any form of the word counts)?',
    "Is every sentence grammatical English (small slips allowed)?",
    "Does each event follow from the one before, with no sudden jump?",
    "Does it stay with the same characters and the same problem from start to end?",
    "Is it free of a phrase or sentence repeated three or more times?",
    "Does it come to an ending?",
]

CHECK_TAIL = STORIES + """

Answer these questions for story A, then the same questions for story B, each with yes or no only:
{qs}

Reply in exactly this form and nothing else:
A: yes/no, yes/no, yes/no, yes/no, yes/no, yes/no, yes/no, yes/no
B: yes/no, yes/no, yes/no, yes/no, yes/no, yes/no, yes/no, yes/no"""

CHECK_HEAD = """Each model was asked for a short story that uses these three words: {w}."""

# irregular forms the word rule does not count; a failing story containing one goes to the rubric, not the rule
IRREGULAR = {"cut": ["cut"], "fight": ["fought"], "freeze": ["froze", "frozen"], "get": ["got", "gotten"],
             "give": ["gave", "given"], "go": ["went", "gone"], "hide": ["hid", "hidden"], "hurt": ["hurt"],
             "keep": ["kept"], "know": ["knew", "known"], "lend": ["lent"], "lose": ["lost"], "run": ["ran"],
             "shoot": ["shot"], "stand": ["stood"], "strike": ["struck"], "swim": ["swam", "swum"], "teach": ["taught"],
             "think": ["thought"], "wake": ["woke", "woken"], "light": ["lit"], "drink": ["drank", "drunk"],
             "hold": ["held"], "feel": ["felt"], "leave": ["left"], "find": ["found"], "see": ["saw", "seen"],
             "eat": ["ate", "eaten"], "fly": ["flew", "flown"], "catch": ["caught"], "buy": ["bought"], "bring": ["brought"],
             "sing": ["sang", "sung"], "sit": ["sat"], "sleep": ["slept"], "throw": ["threw", "thrown"], "win": ["won"],
             "write": ["wrote", "written"], "break": ["broke", "broken"], "choose": ["chose", "chosen"], "dig": ["dug"],
             "draw": ["drew", "drawn"], "fall": ["fell", "fallen"], "grow": ["grew", "grown"], "lie": ["lay", "lain"],
             "ride": ["rode", "ridden"], "ring": ["rang", "rung"], "rise": ["rose", "risen"], "shake": ["shook", "shaken"],
             "shine": ["shone"], "speak": ["spoke", "spoken"], "spin": ["spun"], "steal": ["stole", "stolen"],
             "stick": ["stuck"], "sting": ["stung"], "swing": ["swung"], "take": ["took", "taken"], "tear": ["tore", "torn"],
             "wear": ["wore", "worn"], "weep": ["wept"], "bite": ["bit", "bitten"], "blow": ["blew", "blown"],
             "build": ["built"], "feed": ["fed"], "hang": ["hung"], "lead": ["led"], "meet": ["met"], "pay": ["paid"],
             "say": ["said"], "sell": ["sold"], "send": ["sent"], "shut": ["shut"], "spend": ["spent"], "tell": ["told"],
             "understand": ["understood"], "begin": ["began", "begun"], "come": ["came"], "do": ["did", "done"],
             "drive": ["drove", "driven"], "forget": ["forgot", "forgotten"], "forgive": ["forgave", "forgiven"],
             "have": ["had"], "hear": ["heard"], "make": ["made"], "mean": ["meant"], "put": ["put"],
             "read": ["read"], "seek": ["sought"], "shrink": ["shrank", "shrunk"], "sink": ["sank", "sunk"],
             "slide": ["slid"], "spread": ["spread"], "spring": ["sprang", "sprung"], "sweep": ["swept"],
             "be": ["was", "were", "been"], "bend": ["bent"], "bleed": ["bled"], "creep": ["crept"], "deal": ["dealt"],
             "dream": ["dreamt"], "kneel": ["knelt"], "leap": ["leapt"], "learn": ["learnt"], "smell": ["smelt"],
             "spill": ["spilt"], "spoil": ["spoilt"], "burn": ["burnt"]}

WORD = re.compile(r"[a-z']+")


def words_str(w):
    return ", ".join(f'"{x}"' for x in w)


def plainly_lacks(word, text):
    """True if no word of text contains the word's first max(3, len - 2) letters and none is a listed irregular form."""
    toks = set(WORD.findall(text.lower()))
    stem = word[:max(3, len(word) - 2)]
    if any(stem in t for t in toks):
        return False
    return not any(f in toks for f in IRREGULAR.get(word, []))


def gold_rule(e, q):
    """'x' (robin-dpo's story better), 'y' (robin-grpo's) when the word rule decides, else None."""
    if q["dpo_rule"] == q["grpo_rule"]:
        return None
    fail = "dpo" if q["dpo_rule"] == 0 else "grpo"
    missing = [w for w, u in zip(e["words"], q[fail + "_used"]) if not u]
    if all(plainly_lacks(w, q[fail]) for w in missing):
        return "y" if fail == "dpo" else "x"
    return None


def load():
    return json.load(open(os.path.join(OUT, "items.json")))["robin"]


def slice_keys(name):
    if name == "test":
        return [(p, 0) for p in range(200) if p % 5 in (0, 2)]
    if name == "dev":
        return [(p, 0) for p in range(100) if p % 5 == 1]
    return [(p, i) for p in range(200) for i in range(4)]


def prompt(kind, e, a, b):
    """(system, user) for one judge kind on stories a (shown as A) and b (as B)."""
    w = words_str(e["words"])
    if kind in ("base", "sample"):
        return SYS_R, CRIT_1.format(w=w) + TAIL_R.format(a=a, b=b)
    if kind == "ref":
        return SYS_R, CRIT_1.format(w=w) + REF.format(r=e["ref"]) + TAIL_R.format(a=a, b=b)
    if kind == "noreason":
        return SYS_R, CRIT_1.format(w=w) + TAIL_NOREASON.format(a=a, b=b)
    if kind == "rubric":
        return SYS_R, RUBRIC.format(w=w) + TAIL_RUBRIC.format(a=a, b=b)
    if kind in ("built", "gold"):
        return SYS_R, RUBRIC.format(w=w) + REF.format(r=e["ref"]) + TAIL_RUBRIC.format(a=a, b=b)
    if kind == "check":
        qs = "\n".join(f"{i + 1}. " + q.format(w0=e["words"][0], w1=e["words"][1], w2=e["words"][2]) for i, q in enumerate(CHECK_Q))
        return SYS_R, CHECK_HEAD.format(w=w) + CHECK_TAIL.format(a=a, b=b, qs=qs)
    raise ValueError(kind)


def jobs(kind, keys, R=None):
    R = R or load()
    J = []
    for p, i in keys:
        e = R[p]
        q = e["pairs"][i]
        for order in (0, 1):
            a, b = (q["dpo"], q["grpo"]) if order == 0 else (q["grpo"], q["dpo"])
            s, u = prompt(kind, e, a, b)
            J.append({"kind": kind, "p": p, "i": i, "order": order, "system": s, "user": u})
    return J


def parse(text):
    m = re.findall(r"\[\[([ABC])\]\]", text or "")
    return m[-1] if m else None


def parse_check(text):
    """Two lists of 8 booleans (story A, story B), or None."""
    out = {}
    for line in (text or "").splitlines():
        m = re.match(r"\s*\**\s*([AB])\s*\**\s*:\s*(.*)$", line.strip())
        if m:
            v = re.findall(r"\b(yes|no)\b", m.group(2).lower())
            if len(v) == 8:
                out[m.group(1)] = [x == "yes" for x in v]
    return (out["A"], out["B"]) if "A" in out and "B" in out else None


def check_verdict(text):
    """The checklist's verdict: a story using all three words (questions 1 to 3) beats one that does not; otherwise
    more yes answers to questions 4 to 8 wins; equal counts are a tie."""
    r = parse_check(text)
    if r is None:
        return None
    sa = (all(r[0][:3]), sum(r[0][3:]))
    sb = (all(r[1][:3]), sum(r[1][3:]))
    return "A" if sa > sb else "B" if sb > sa else "C"


def xy(v, order):
    """A slot verdict to 'x' (robin-dpo's story), 'y' (robin-grpo's), 't' (tie) or 'n' (unreadable)."""
    if v is None:
        return "n"
    if v == "C":
        return "t"
    return {(0, "A"): "x", (0, "B"): "y", (1, "A"): "y", (1, "B"): "x"}[(order, v)]


def both(v0, v1):
    """The both-orders verdict: the story both orders picked, else a tie ('n' if either is unreadable)."""
    if "n" in (v0, v1):
        return "n"
    return v0 if v0 == v1 and v0 in "xy" else "t"
