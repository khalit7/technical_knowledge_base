# Expert check, lesson 10 (Speculative decoding), final polish

**No errors in the changed sentences.** Both errors of round 5 are fixed.

## Checked and correct

- **The head's cache (round 5).** "Outside the guessing, a pair is ..." and "and working memory" are both in, and agree with the table above them and the server logs.
- **Section 6, what comes out and goes back in.** vLLM 0.35.0's `llama_eagle3.py` returns the layer's output vector; the scores are computed from it, and it is copied into the place of the 7B's states for the next guess. The scores use it after the head's last normalisation, the next guess by default before it. "One vector" is a fair simplification; no change needed.
- **Section 6, cache room.** 192,512 against 160,768: both logs.
- **Section 6, MTP.** DeepSeek-V3's module joins the main model's hidden state at a token with the embedding of the next one, and predicts the one after that. In the example that is the place after " have", guess 1's (paper, eq. 21, k = 1).
- **Section 3, q = 1.** 20 kept; 80 split 0.5 to 0.3 gives 50 and 30: p again.
- **Section 4, the 0.5B's pass.** "Likely" matches the aside, which says it was not profiled.
- **Section 5.** Little cost for one user: lookup's step on chat is 1.01 plain ones at 1 user, 1.08 at 4, 2.15 at 64.
- **Section 7, the schedule at 64 users.** The server's table is 4 guesses for 1 to 63 requests, 0 from 64. An answer takes about 162 steps, so with 64 running about 0.40 answers end per step; 34% of the steps guessed, and 51.5% of the tokens came from them. The stated reason accounts for that, and agrees with the aside's "about 52%".
- **Summary, the shorter plain step.** It follows from section 4's formula when the drafter's time and the extra time of the check stay the same: chat in the loop goes from 0.85 (12.1 ms) to 0.63 (8 ms), edit from 1.60 to 1.19. "Not measured" is said.
- **Section 1, setup, lesson 11's title:** right.
- **Advanced A0.** "Fig. A1" is the caption of that stage ("Fig. A1 · one round of speculation, real tokens"); A2 to A5 follow in order.

Script: expert_l10/final/chk.py. CPU only.

Clear to publish
