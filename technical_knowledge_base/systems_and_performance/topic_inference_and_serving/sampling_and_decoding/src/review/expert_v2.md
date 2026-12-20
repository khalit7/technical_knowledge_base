# Lesson 2 (sampling_and_decoding), expert review v2, 2026-12-20 (round 2: changes only)

## Errors
1. **Section 5 aside: "Four more steps sit between the penalties and temperature ... Logit bias also carries min_tokens ..."** min_tokens lives in the logit-bias processor (v1/worker/gpu/sample/logit_bias.py:94-97). That processor runs before the penalties (sampler.py:69-76; thinking budget :257). Fix: "Three more steps sit between the penalties and temperature (banned words, custom processors, thinking budget); the logit-bias step also carries min_tokens."

## Doubtful but defensible
- **A8: "a request may ask for at most 20 (max_logprobs)"**. Section 1 now says "by default ... a server can raise". A8 should add "by default" so the two tabs agree.
- **"none asks for processed log-probabilities"** (section 2 aside; A8 "no processed log-probabilities are asked for"). logprobs_mode is a server setting (sampler.py:306), so a request cannot ask for processed log-probabilities. Say "the server does not return processed log-probabilities".
- **Section 2: "in one pass over the whole vocabulary"**. FlashInfer's sampler and the Triton pivot search both sweep the vocabulary several times. "without walking the tokens one by one" would be safer.
- **Section 6: "Between fields, 425 ... plus tokens that start the next key (", ␣", "name)"**. In l2_mask.json, `"name` is in the 425 at steps 1 and 2 (before the first field). Between fields (steps 9 and 10) the extras are `"`, ` "` and `"a`. Say "before each key" or list `"a` too.
- **A6: the second link is labelled "migration guide"**, but its target and both quotes ("even at the parameter's default value", "No other setting replaces it") are the API-version page migration-2026-10-21. Label it so. "such a request has to stay on 2023-06-01" is stronger than the source's "either stop sending the parameter, or keep that request on 2023-06-01".

## Checked and correct
- **18.11 ms**: l2_desk.json greedy c64 median is 18.1149. No 18.12 is left.
- **First differences**: my own 1-based recount from l2_det.json gives 14 to 154, 10 to 246 and 19 to 154 (14, 14 and 13 of 16). The two 64-user runs differ on 11 answers; the answers total 3,601 tokens.
- **Sampling path**: srv_l2_desk.log:44 says "Using FlashInfer for top-p & top-k sampling" (runner v1/worker/gpu). The condition is at sampler.py:301-312. Cost rows 2 and 3 used FlashInfer; the min-p row (no top-k or top-p) and the seeded runs used Gumbel-max. Section 2 and A8 are correct.
- **Top-p**: the Triton kernel is used whenever HAS_TRITON (topk_topp_sampler.py:212); sorting is the fallback.
- **146,899 / 225 / 422**: my strcount.py, rerun on the tokenizer at a09a354, gives the same counts.
- **Settings**: the opening's T 0.7, top-k 20, top-p 0.8, without the 1.05 penalty, are correct. So is max_logprobs in section 1.
- **Section 5**: 64 ÷ 18.1149 ms = 3,533. The 3,191 is out_tok_s, all output tokens over the run's whole wall time (l2_runs.py:138). 18.11 ÷ 9.72 = 1.9; lesson 0's 7.77 ÷ 3.10 = 2.5. The comment is quoted verbatim, and the note that it fits the repetition penalty only is right.
- **Section 9**: the bf16 spacings are right. Prefix caching is off in l2_det and l2_detbi. 34.7 ÷ 18.1 = 1.9.
- **A6**: every quote matches src/inputs/.
- **Spare rows**: 152,064 = 128 × 1,188; 399 and 271 are right.
