# Lesson 7 expert review v3 (round 3, changes only)

## Errors

1. **Advanced, Further reading:** "the legacy path's src/policies/cache_aware.rs and admission.rs are cited in section 7's aside". The aside cites only src/policies/admission.rs (L607, L659). **Fix:** add the other file to the aside, or name only admission.rs.

No other errors in fix_r2 items 1 to 13.

## Doubtful but defensible

- **Section 4: "the first 192 − 128 = 64 questions went in arrival order".**
  - The fallback is checked once per prefill batch (planner.py `_active_ranker`).
  - The batch that brings the queue down past 128 still goes in arrival order, so 64 is a lower bound.
  - Better: "at least 64".
- **Section 7, shared system prompt: "every request goes there".**
  - This matches policies_reorg/cache_aware.rs: only prefix holders are candidates, prefer mode takes the first one admitted, and admission is off by default.
  - But requests that arrive before A's cache events reach the router are routed by power of two choices, and these can seed B.
  - Better: "once the router knows A holds it".
- **hrrn.** At 1.0.1 its ratio counts tokens, not seconds: tokens prefilled since arrival over uncached tokens (hrrn.py `_key`). The docstring says this equals the time ratio when throughput is constant. Acceptable.
- **Section 1: "their size is set by the prefill chunk".** The reserve is 512 MiB + 1.5 × chunk + a CUDA-graph term (memory_hook.py L319 to L330). "Mostly set by" would be exact.
- **Section 6: "251 ms apart".** The gap from batch 1 to batch 2 is 258 ms in all three repeats; the later gaps are 249 to 252. The arithmetic still holds: 1,052 against 1,057 measured.

## Checked and correct

- **Item 1.** My rerun of batch_spacing_v2.py gives batches of 1, 8, 8, 8, 8, 8, 8, 8, 7, the last taking 212 to 214 ms. The median prompt's pause is 977 ms from the JSON, against 978 on the page. 28 of 256 answers have no pause.
- **Item 2.** The first-sent prompt's pause is about 1,986 ms from the JSON (page 1,982). 2,008 ms is the median of the runs' longest pauses.
- **Item 5, the pause rule.** It matches scheduler.py: prefill before decode (L5094 to L5125), the chunked request resumed first (L5464 to L5477), and `prefill_decode_interval` None, which becomes 0 (L1594). Dynamic chunking needs pp_size > 1. So pieces run back to back by default; the Tempting box and summary agree.
- **The 20,000-token example.** ceil(20,000 / 4,096) = 5 pieces, so 5 batches. The page claims a count of batches, not equal times.
- **Items 4 and 9.** hrrn.py L15 is right. 1.7 s and 6.0 s are the 96-question medians. All l7_order.json values match.
- **Others.** vLLM's default block of 64 (cache.py L185) is right, and the desk pins 0.9. The logprobs line has no comment. Section 1's sums are right. "Roof" survives only in a code comment. Items 8, 10, 12 and 13 are present.
