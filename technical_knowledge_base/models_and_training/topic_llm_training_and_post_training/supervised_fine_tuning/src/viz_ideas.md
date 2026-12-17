# Visual ideas, lesson 8
- Built: sample cards before and after; the SFT loss curve and weight change; the example's tokens and the special tokens'
  probabilities at a story's end (log scale); the mask over the example, the prompt's share of the loss, masked against
  unmasked over three seeds; distinct examples and noisy data; the learning-rate sweep; epochs against forgetting with
  the replay point; RFT against its control; the pipeline; the Tulu 3 four-rule mask widget (Advanced).
- Not built: a packing stepper on robin's own batches (robin's rows rarely fit two examples, so it would show little);
  a per-token loss strip of robin-base against robin-sft on one story (where the loss fell: the start and the end).
