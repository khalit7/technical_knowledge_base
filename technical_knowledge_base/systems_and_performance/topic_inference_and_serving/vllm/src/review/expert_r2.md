# Lesson 6, expert review v2 (changes only)

No GPU. Scripts in `review_work/expert_l6/`.

**The author's correction: confirmed.** The step model's 237 mixed steps have a median of 71.3% cache (169k). My "150k (64%)" matches nothing: whole-run medians are 69% for the closed loop and 42% for random arrivals.

## Errors

1. **Summary: "about 17.6 per 100,000 cached tokens ... (24.6 in this workload)"**. Taken as proportional, that gives 29.7 ms at 169k. The fit is a line, -4.5 + 17.6 per 100k: zero near 25k, 25.2 at 169k. Fix: "about 17.6 ms per 100,000 cached tokens above about 25,000".
2. **"about four prompts a step (2,048 ÷ 512 = 4)", "4.4 prompts per such step", "5.6 ms"**. 4.4 counts requests with prompt tokens, and a chunked prompt counts in two steps and pays in both. In tokens, the closed loop's 77 mixed steps carry 3.42 prompts' worth (1,751 tokens: the budget less about 256 decode tokens). Share = 24.6 ÷ 3.42 = 7.2 ms, so 62.5 ms and 16.0 a second, not 16.4. Random: 1.79 prompts' worth, no change. Say "about 3.4 prompts' worth".
3. **Check answer: "in fours ... about 60.9 ms"**. 60.9 is the 4.4 figure. In fours: 25.3 + 30.0 + 6.2 = 61.5.
4. **Section 10: "Machine code compiled for one generation does not run on another"**. Too strong. A cubin for sm_X.y runs on sm_X.z with z >= y, so sm_80 code runs on sm_86 and sm_89 (CUDA Programming Guide, binary compatibility). Fix: "on a newer major generation".

## Doubtful but defensible

- The 169k is the step model's set (200+ decoding). The table's set (8+) has a mixed median of 136k: say which. Triton's own slope is 3.0 ms per 100k, so "within 2.5 ms of zero" holds only in these bins.
- "Attention is left out for a step that carries a prompt because...": a piecewise graph always leaves attention out. FA2's capture with one-token queries is why no *full* graph covers a mixed step (flash_attn.py L699 to L712).
- Two 13.9s: the whole random run is 13.93 a second, and so is the window's prompt rate. The Advanced tab's "lower than its window" (mean 14.6) invites misreading. The "15.2 s" is summed GPU time. The closed loop's own window: 16.9.
- Reading time: move into asides the setup's Transformers-backend parenthesis, section 8's "which is which" and section 1's tensor-parallel memory detail.

## Checked and correct

- Table cells and counts, both backends.
- flash_api.cpp L647 to L653 in mha_varlen_fwd (L564); 7 = 28/4; 17.6/3.9 = 4.5; 3.9 ms per 100k ≈ one cache read (5.7 GB at about 1.5 TB/s).
- The puzzle's logic follows, given error 2.
- 13.9 and 15.2 (first repeat, 232 of 977 steps); 16.3 and 17.7 (whole runs, medians of 3); Triton: max 235 over the repeats, TTFT 161/325 ms, p99 0.38/3.52 s.
- 13.6 ms; 79.9 ms.
- Section 10's terms against the world README: three libraries, 17 min, CUDA 11.5, the PTX rule, CUDA_HOME.
