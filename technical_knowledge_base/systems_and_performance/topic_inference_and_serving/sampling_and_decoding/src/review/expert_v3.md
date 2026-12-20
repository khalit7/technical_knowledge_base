# Lesson 2 (sampling_and_decoding), expert review v3, 2026-12-20 (round 3: changes only)

## Errors
1. **Section 5 aside: "lower than 64 ÷ 18.11 ms ≈ 3,534"**. This is computed from the rounded 18.11. l2_desk.json gives a median of 18.11490, and 64 ÷ 18.1149 = 3,533.0. Fix: "≈ 3,533".
2. **Section 6: "leaves a text that can still be finished as valid JSON"**. This is too weak: the grammar enforces the schema, not just JSON. In l2_mask.json, step 3 allows only n, na, nam and name, and step 11 only a, ag and age, although other keys would be valid JSON. Fix: "as JSON that matches the schema".

## Doubtful but defensible
- **Section 9, split-K as "Thinking Machines' explanation"**. Their post also names a second cause: a different tensor-core instruction or tile "if the batch size is very small". The aside's one-row test (22 differences at every size from 2 to 128, none alone) fits a kernel switch at one row better than split-K. Suggest "splits a long sum across cores, or switches to another tile or instruction".
- **"Thinking Machines put most of their own slowdown (26 s to 55 s) down to kernels not yet optimised"**. The post says "Much of the slowdown comes from ... the FlexAttention integration in vLLM", and an improved attention kernel brought it to 42 s. Say "much of it, to an attention kernel not yet optimised (42 s with a better one)".
- **Penalty, 0.04 ms at 64 users**: correct from the medians (18.3064 − 18.2638). The repeats do not overlap (18.256 to 18.278 against 18.296 to 18.335). 0.01 ms at 1 user is correct.

## Checked and correct
- **Section 6**: step 0 allows 7 tokens, all braces; {\n passes and ``` fails. The 3 key starters are `"`, ` "`, `"name` at steps 1 and 2, and `"`, ` "`, `"a` at steps 9 and 10. Compile takes 6.717 ms; the first TTFTs (20.1 to 20.4 ms) are not above the repeats' (20.5 to 20.6).
- **bf16**: 8 significant bits (7 stored); 16 ÷ 2^7 = 0.125; 0.25 between 32 and 64.
- **vLLM's invariant matmul** (model_executor/determinism/batch_invariant.py, matmul_kernel_persistent): one program per output tile, a fixed K loop, and a BLOCK_K fixed per shape (batch_invariant_configs.py:1402). "On one core, tile by tile in a fixed order" holds. Lesson 1, section 6 does show mixed steps.
- **Order**: sampler.py:69-76 runs bias, penalties, bad words and custom processors; :257 the thinking budget, then temperature, min-p and top-k/top-p. The grammar bitmask (model_runner.py:1774) comes before the sampler, and min_tokens is in logit_bias.py:94. The summary matches.
- **Stop strings**: output_processor.py:853-858 detects the match and trims the surplus; :907-910 aborts in the engine core; :797 drops later outputs. Extra steps can happen, and their tokens are neither sent nor counted.
- **Emoji**: l2_detok.json streams null, null, then " 🐻"; the ZWJ, ❄ and VS16 come over the next 4 tokens. It goes through DecodeStream (detokenizer.py:108, 241). 13 tokens and 36 bytes.
- **359**: polar.ids ends in 151645 (<|im_end|>). l2_hf has 359 positions, argmax agreement on 354 and a maximum difference of 0.75.
