# Expert review v4: lesson 1 (round 4, changes only)

Sources: l1_vllm.json, l1_toy.json, numbers.json, runs/vllm_sweep.json, world README, lesson 3 and hardware lesson 4. Script: expert_l1/r4_check.py. No GPU.

## Errors

1. Section 6: "a 132 ms gap matches a step that also carries a full 2,048-token piece of someone's prompt." The 64-user sweep sends 512-token prompts (vllm_sweep.json: "512 in, 256 out"). vLLM's 2,048-token budget per step also counts the 64 decode tokens. So the long step is 64 decodes plus about 1,984 tokens from about four new 512-token prompts, which arrive together because requests finish in waves. Fix: "a step filled to the 2,048-token budget: the 64 decodes plus pieces of about four new 512-token prompts". Also change "a newly arrived prompt's prefill" to "new prompts".
2. Same paragraph: "128.0 ms for 2,048 prompt tokens, the most one step takes on this card." The 2,048 is vLLM's default max_num_batched_tokens, not a limit of the card. It is not the maximum either: the 8,192-token prefill takes 568.1 ms in 4 chunks, 142 ms per chunk on average. Fix: "one full 2,048-token step (vLLM's default budget) at short context".

## Doubtful but defensible

- "at 512 tokens ... about 2 ms (1.1 to 4.4 ms across this lesson's sweep)". The range is right (1.09 at 32 tokens, 4.39 at 8,192). But this sweep gives 1.53 ms at 512; the 1.96 is lesson 0's run.
- 12.1 against 11.24 ms: the p90 ITL of 12.9 ms confirms that most steps are decode-only. The 0.85 ms excess comes from longer contexts: 512 to 768 tokens here, against 32 to 544 in lesson 3 (about 0.8 ms more KV read).
- "1.54 times": unrounded it is 14.62 / 9.46 = 1.546, so 1.55. "Between 96 and 256": the ratio is 1.50 to 1.55 only at 96 to 160 tokens. At 192 and 256 it is 1.30 and 1.21, below 16 and 64 tokens (1.33). Say "96 to 160".
- Section 1's 2.8 times is right (116.88 / 41.71). The n-squared attribution is plausible: my FLOP count gives about 2.5 times, and the explicit mask's n x n scores add bytes.

## Checked and correct

- 128.05 ms at 2,048 tokens. ITL median 12.09 and p99 132.17. TPOT 18.3 and 19.5. Lesson 3's 11.24 ms at 64 requests.
- 11.5%: 1.835 / 15.976 = 11.49%.
- 8.41 = 8.397 + 0.017. 8.414 / 9.73 = 86.5%.
- 4 x 28 x 3,584: 28 heads x 128 = 3,584 multiply-adds for the scores and 3,584 for the values, at 2 FLOPs each. That gives 401,408 FLOPs per cached token, 0.21 GFLOP at 512 tokens and 12.85 at 32,000.
- 118 (128 x 13.05 / 14.141) and 94 match hardware lesson 4, which gives both and says "about 100" for a 128-token prompt. 142 = 131 x 14.14 / 13.05.
- 1.96 + 0.005 + 33.143 = 35.104. The grouped-query attention caption, the MLPerf wording, the "room set aside" wording and the 16,384 exception are all correct.
