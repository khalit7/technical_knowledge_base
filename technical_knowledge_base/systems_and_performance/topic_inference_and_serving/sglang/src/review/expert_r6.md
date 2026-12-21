# Lesson 7 expert review v6 (round 6, final: changes only)

## Errors

1. **Advanced, bounded LPM.**
   - The page says: "These prompts are 1,027 to 1,173 tokens, so the gate stays shut".
   - The aside is about the 192-question run, which is 1,027 to 1,276 tokens (l7_order.json, *_burst192). 1,173 is the maximum of the 96-question runs and of section 3's scarce run only.
   - **Fix:** "1,027 to 1,276". The conclusion stands: every prompt is under 4,096.
2. **Section 3 citation (minor).**
   - adapter.py L581 only stores page_size on the adapter.
   - It reaches the Rust core's config at L634 (`page_size=params.page_size`).
   - **Fix:** cite L634.

## Doubtful but defensible

- **Section 6, "Traced in repeat 0".**
  - The 15 gaps are traced. I recomputed them: 73.1 to 73.7 ms, each holding exactly 2 first tokens.
  - The 142.1 ms gap's stream was not kept, so l7_gaps.py places its window by estimate. The 4 first tokens near it are 32.9, 33.5 and 31.9 ms apart, and 4 × 33 + 12 ≈ 142 ms.
  - Add "(window placed by estimate)".
- **Summary, mixed steps.**
  - "Medians match" holds: first token 61.1 against 59.0 ms, p99 gap 39.8 against 39.2 ms.
  - "Tails worse" holds: first-token p99 144.1 against 120.3 ms, longest gap 85.6 against 71.9 ms.
  - Closed loop: 770.7 ms at chunk 4,096, and 389.4 ms at chunk 2,048 against vLLM's 383.2 ms.
- **Section 7, the gloss of types.rs L757.** It is an interpretation of a one-line comment; "likely" would be honest.
- **Section 4, "only reorders".** This is right even though planner.py L397's comment says "only one runs". Only the rankers read temporary_deprioritized; lpm's infinite sort key puts followers last.

## Checked and correct

- **A, 1 and 7:** the loop is introduced once, at the end of section 1, and referenced afterwards. The in-batch sequence is consistent, and lpm's gain is honestly not split from the reordering.
- **2:** there is no a3 before step 5.
- **3:** the per-prompt figure is 31 ms: (73.7 − 12)/2 = 30.9 and 251/8 = 31.4. 28/512 × 31 = 1.7 ms, which is a quarter to a half of 6.3 ms.
- **4:** unified_radix_cache.py L1966 page-aligns the key. The run used the Rust core.
- **5:** 30.68 − 14.3 − 7.0 = 9.38, against 9.37 logged.
- **6 and 12:** the L757 quote has its full stop.
- **15:**
  - SGLang's hits: 17 × 1,017, 1 × 1,019, 29 × 14 and 1 × 0.
  - vLLM's hits: 18 × 960 and 8 partial hits of 640 to 896 tokens.
  - 14 + 1,000 + 3 matches documents() in l7_traces.py.
- **8 to 11, 13, 14, 16:** hedged honestly.

## Scores (out of 10)

| Section | Score |
|---|---|
| 1 | 9 |
| 2 | 9 |
| 3 | 9 |
| 4 | 8.5 |
| 5 | 9 |
| 6 | 8.5 |
| 7 | 9 |
| Summary | 9 |
| Advanced | 8.5 |

Nothing blocks a newcomer. Error 1 is a single wrong number.
