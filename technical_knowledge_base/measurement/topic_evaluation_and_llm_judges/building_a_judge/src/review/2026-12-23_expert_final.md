# Expert check of the final polish, lesson 7

## Errors

1. Opening: "Surviving lesson 6's bias tests (order, length and style, self-preference, rewording)". Lesson 6 did not test self-preference on robin. Its section 5 says why robin cannot test it. Fix: "(order, length and style, rewording; self-preference could not be tested on robin)".

2. S4: "its one-order numbers carry position bias that lands on robin-grpo's story whenever that story is shown first; both orders removes that pull and leaves its real, weak signal." Position bias does not raise J. A pure slot-picker has sensitivity 1 and specificity 0 (or the reverse), so J = 0; bias only trades one rate for the other (24/28 against 18/52). Qwen's single-order J (0.170, 0.203) exceeds both orders (0.082) because requiring the two orders to agree turns most picks into ties, which discards the signal each order carries. Fix: "Requiring the two orders to agree turns most of Qwen's picks into ties and discards the little signal each order carried; position bias itself does not raise J (a pure slot-picker scores 0)."

## Doubtful

- S8 Why: "Its rates' standard error is √(0.809 × 0.191 / 80) = 0.044". This is the combined term √(q(1−q)/m), which holds only with equal rates and a proportional split; it is not either rate's own standard error. Better: "the uncertainty its rates bring, √(q(1 − q)/80) = 0.044".

## Checked and correct

- **(1)** The S6 aside now opens with the checklist: 64/800, then q0 49/52 and q1 9/28, giving 0.085, then lesson 6's prompt. The antecedent is fixed.
- **(2)**
  - "Unlimited verdicts" comes first; "tighter or cheaper" is defined.
  - "Many items make p exact ... below it, no number of items helps" is correct.
  - The So far condition is stated once.
- **(3)**
  - The "not resolved" marks are all correct.
  - Claude's one-order intervals (−0.100 to 0.000 touching 0; −0.102 to +0.174) are right.
  - In the coin Check, a majority of three with p > 0.5 beats one coin; the fair-coin caveat is right.
- **(4)**
  - The rule's example matches jobs7.plainly_lacks. The stem is the first max(3, len − 2) letters, so "run" is in "running"; "ran" is in IRREGULAR["run"]. A failing story that is not plainly lacking leaves the rule undecided, and the pair goes to Opus.
- **(5)**
  - The ±0.17 to ±0.2 half-width holds for the prompt levers.
  - Lesson 6's two criteria are as stated.
  - −0.088 (−0.279 to +0.083) is correctly not resolved.
  - The unreadable test matches the parser: the last [[A|B|C]] anywhere, so "no bracketed verdict anywhere" is right.
  - "A jury yes needs Claude's and Qwen's yes" is correct. Qwen 1.5B's both-orders verdicts are only tie or unreadable, so a two-of-three yes majority requires Claude's and Qwen 7B's yes. That gives the 5 jury yeses.
