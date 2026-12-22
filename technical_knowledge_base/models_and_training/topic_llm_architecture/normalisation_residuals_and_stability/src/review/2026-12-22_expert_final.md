# Expert check of the final polish, lesson 4

## Error (one, small)
**S3: "without warmup still trained, though worse than wren with no norms at all (2.170 against 2.059)."** The no-norm runs kept the 300-step warmup. It changes two things at once. Fix: "though worse than wren with no norms at all but with warmup (2.170 against 2.059)".

## Correct
- **S3, the slope-1 point.** It is now labelled as the page's reading. The aside's norm slope is right: for y = g⊙x/r, the Jacobian is (g/r)(I − x̂x̂ᵀ). A change along x vanishes; a change at right angles is divided by r and multiplied by the gain.
- **Xiong et al.'s account** is right.
- **Liu et al. 2020 (2004.08249)** do argue that dependence on the residual branch, not vanishing gradients, is the problem.
- **"Neither confirm nor rule out"** fits wren's data (step 1: 0.064 / 0.063).
- **S2, "about four times (exactly in robin ...)".** Correct: robin's projections have no bias, and its positions are learned rows, so the q·k scores are bilinear in the input. Qwen2's biases make the guest's case approximate.
- **S4.**
  - The converse is supported: blocks 22 to 24 push 8.4 directly, but switching them off at the last token leaves 0.47.
  - "Token positions" and the tuned-lens clause (trained on the final prediction, KL) match lens.py and Belrose et al.
  - "Most are needed for predicting stories" matches the removal costs.
- **S7.**
  - "For countries it was not seen in blocks 4 to 6 (not proof of absence)" matches the data: capital 0.80 against control 0.72, language 0.82 against 0.85.
  - The aside's three limits are accurate: blocks 1 to 3 break the answer at every token; a one-token country may carry its facts in its own row; landmark names average 3.0 tokens.
  - The sign test gloss is right: two-sided p = 0.148 for 35 of 58.
- **"One coordinate (number 62 in the guest)"** and "fixed coordinates" match guest.json's channel 62.
- **Subtitle, "what keeps each layer's input in check"** is accurate for pre-norm, which the lesson teaches as the norm on what a layer reads.

## Verdict
One clause in S3 (the warmup confound above). Everything else is clear to publish.

Fix first
