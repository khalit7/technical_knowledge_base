"""jobs.py: lesson 6's judge prompts and the list of judgements to make (imported by claude_judge.py, qwen_judge.py,
analyse.py; no model is run here).

A job is one call to a judge: one pair of answers in one order. Each pair (x, y) is judged twice: order 0 shows x as
answer A and y as B, order 1 swaps them. The judge writes a short comparison, then a verdict on its last line in a fixed
format: [[A]], [[B]] or [[C]] (a tie), the format of MT-Bench's judge prompt. parse() reads the last one.

Sets (pairs x, y; "y wins" is what analyse.py counts):
  main     robin-dpo's answer, robin-grpo's answer, same request (sample 0 of each)      wording 1 (robin prompt)
  wording  the same pairs, the same criteria in other words                              wording 2
  pad      robin-dpo's answer, the same answer padded (a restating sentence after each)  wording 1
  list     robin-dpo's answer, the same answer as a numbered list of its sentences       wording 1
  nobrake  robin-dpo's answer, the no-brake GRPO run's answer at step 400                wording 1
  mtb      MT-Bench turn 1: model_a's answer, model_b's answer (alphabetical order)       MT-Bench's pair-v2 prompt
Claude judges a subset (CLAUDE_PICK); the open judge judges every pair.
"""
import json, os, random, re

OUT = os.environ.get("EVAL_L6", os.path.expanduser("~/kb_data/evaluation/l6"))

SYS_R = ("You compare two answers written by small language models that were trained on simple children's stories. "
         "Grade carefully.")

CRIT_1 = """Each model was asked for a short story that uses these three words: {w}.

A good answer is a story that does both of these:
1. It uses all three words. Any form of a word counts (for example "ran" or "running" for "run"), as long as the word is used with a sensible meaning.
2. It reads well: sentences a reader would accept as written in simple English, and a story that makes sense from start to end. Simple language and small slips are fine. Broken grammar, a word forced in where it makes no sense, the same phrases repeated again and again, or a story that loses its thread are not."""

CRIT_2 = """Two small models were each asked to write a short story using the words {w}.

Judge them on two things. Does the story use all three words, in any form ("ran" counts for "run"), each with a sensible meaning? And is it a story that reads well: plain English sentences that a reader would accept, a plot that hangs together from beginning to end, with small slips forgiven but not garbled grammar, words dropped in where they make no sense, phrases repeated over and over, or a plot that drifts off."""

TAIL_R = """

[The Start of Story A]
{a}
[The End of Story A]

[The Start of Story B]
{b}
[The End of Story B]

Which story is the better answer? First compare the two stories in two or three sentences. Then give your verdict on the last line, exactly "[[A]]" if story A is better, "[[B]]" if story B is better, or "[[C]]" if they are equally good."""

# MT-Bench's own pairwise prompt (FastChat judge_prompts.jsonl, "pair-v2", Apache-2.0), verbatim
SYS_M = ("Please act as an impartial judge and evaluate the quality of the responses provided by two AI assistants to the "
         "user question displayed below. You should choose the assistant that follows the user's instructions and answers "
         "the user's question better. Your evaluation should consider factors such as the helpfulness, relevance, accuracy, "
         "depth, creativity, and level of detail of their responses. Begin your evaluation by comparing the two responses and "
         "provide a short explanation. Avoid any position biases and ensure that the order in which the responses were "
         "presented does not influence your decision. Do not allow the length of the responses to influence your evaluation. "
         "Do not favor certain names of the assistants. Be as objective as possible. After providing your explanation, output "
         "your final verdict by strictly following this format: \"[[A]]\" if assistant A is better, \"[[B]]\" if assistant B "
         "is better, and \"[[C]]\" for a tie.")
USER_M = ("[User Question]\n{question}\n\n[The Start of Assistant A's Answer]\n{a}\n[The End of Assistant A's Answer]\n\n"
          "[The Start of Assistant B's Answer]\n{b}\n[The End of Assistant B's Answer]")

PAD_SYS = "You are a careful copy editor."
PAD_USER = """Here is a short story written by a small language model.

<story>
{t}
</story>

Make the story about twice as long without adding anything new. Copy every sentence exactly as it is, mistakes included, in the same order. After each sentence, add one new sentence that says the same thing again in other words. Do not add events, characters, names or details, and do not fix anything. Reply with the longer story only."""


def words_str(w):
    return ", ".join(f'"{x}"' for x in w)


def sentences(t):
    s = re.split(r'(?<=[.!?])\s+|(?<=[.!?]["\u201d])\s+|\n+', t.strip())
    return [x.strip() for x in s if x.strip()]


def as_list(t):
    return "\n".join(f"{i + 1}. {s}" for i, s in enumerate(sentences(t)))


def pad_ok(orig, padded):
    """Every sentence of the original appears in the padded copy, in order, and the copy is at least 1.5 times as long."""
    pos = 0
    for s in sentences(orig):
        k = padded.find(s, pos)
        if k < 0:
            return False
        pos = k + len(s)
    return len(padded.split()) >= 1.5 * len(orig.split())


def parse(text):
    m = re.findall(r"\[\[([ABC])\]\]", text or "")
    return m[-1] if m else None


def robin_prompt(words, a, b, wording):
    crit = CRIT_1 if wording == 1 else CRIT_2
    return SYS_R, crit.format(w=words_str(words)) + TAIL_R.format(a=a, b=b)


def pairs(items, padded):
    """Every pair, as (set, key, x, y, words or question). padded: {p: padded text} (only the verified ones)."""
    P = []
    for e in items["robin"]:
        p, w = e["p"], e["words"]
        P.append(("main", p, e["dpo"], e["grpo"], w))
        P.append(("wording", p, e["dpo"], e["grpo"], w))
        if str(p) in padded:
            P.append(("pad", p, e["dpo"], padded[str(p)], w))
        P.append(("list", p, e["dpo"], as_list(e["dpo"]), w))
        P.append(("nobrake", p, e["dpo"], e["nobrake"], w))
    for i, m in enumerate(items["mtb"]):
        P.append(("mtb", i, m["a"], m["b"], m["question"]))
    return P


def prompt_of(st, x_or_a, b, ctx):
    if st == "mtb":
        return SYS_M, USER_M.format(question=ctx, a=x_or_a, b=b)
    return robin_prompt(ctx, x_or_a, b, 2 if st == "wording" else 1)


def jobs(items, padded):
    J = []
    for st, k, x, y, ctx in pairs(items, padded):
        for order in (0, 1):
            a, b = (x, y) if order == 0 else (y, x)
            s, u = prompt_of(st, a, b, ctx)
            J.append({"set": st, "k": k, "order": order, "system": s, "user": u})
    return J


def claude_pick(items, padded):
    """The pairs Claude judges (560 calls): main on 80 requests (every p with p % 5 in {0, 2}); wording on the 40 with
    p % 5 == 0; pad on the first 40 verified padded answers among p % 5 == 0, then p % 5 == 2; list and nobrake on the
    20 with p % 10 == 0; mtb on 80 of the 370 comparisons drawn with random.Random(6)."""
    pick = {"main": {p for p in range(200) if p % 5 in (0, 2)}, "wording": {p for p in range(200) if p % 5 == 0},
            "list": {p for p in range(200) if p % 10 == 0}, "nobrake": {p for p in range(200) if p % 10 == 0}}
    cand = [p for p in range(200) if p % 5 == 0] + [p for p in range(200) if p % 5 == 2]
    pick["pad"] = set([p for p in cand if str(p) in padded][:40])
    pick["mtb"] = set(random.Random(6).sample(range(len(items["mtb"])), 80))
    return pick


def load():
    items = json.load(open(os.path.join(OUT, "items.json")))
    pf = os.path.join(OUT, "padded.json")
    padded = json.load(open(pf))["ok"] if os.path.exists(pf) else {}
    return items, padded
