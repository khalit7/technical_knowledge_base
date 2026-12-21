# Lesson 6, expert review v6 (changes only)

No GPU used. Scripts: `review_work/expert_l6/r6.py`, `r6b.py`.

## Errors

None in the five changed passages.

## Doubtful but defensible

1. **Section 3's closed-loop window rate is left unstated.** "263 requests finished in its 449 steps, 0.59 a step": those steps took 20.91 s, so **12.6 a second**, below random's windowed 14.0. Applied to both runs, the window would invert the puzzle. The whole run (512 in 31.39 s = 16.3) is the right number to use. Add one clause: "(12.6 a second, which is why the closed loop's number is its whole run)".
2. **"Block" means two things in section 7.** The picture says "loads one block of a request's keys and values". FA2's key-value tile is kBlockN = 128 positions at head size 128 (flash_fwd_launch_template.h L184). Section 4's cache block is 64 positions. Say "a chunk of a request's keys and values".
3. **Two different 25.1 ms.** The full decode step is 25.1 ms (section 6, L378), and so is the price at 169,000 cached tokens. With the main line's "about 25 ms", a reader may merge the two.

## Checked and correct

1. **Head packing.**
   - The plain picture now carries the mechanism, and the figure labels the tile rows.
   - "4.5 to 5.4 extra reads" agrees with the figure's "of a possible 6".
   - FA2 1b32c5c flash_api.cpp L645 to L653 is the `seqlenq_ngroups_swapped` reshape, and L181 is `kBlockM = 64`. vLLM 0.35.0 flash_attn.py L697 to L719 is the FA2 graph comment.
2. **The price.**
   - The price line, -4.47 + 17.56 per 100k, gives zero at 25,450 cached tokens; 24.33 at 164,000; 24.6 at 165,508; 25.14 at the 168,656 median.
   - The step model's price is m = 24.59.
   - Step 496 (index 495): 78.11 ms at 69.2% (163,700 cached tokens).
   - 79.9 and 61.5 recompute.
3. **Random arrivals.**
   - The window is 232 steps, 15.15 s, with 212 finished: 13.99 a second. Prompts read: 13.93 a second. Answers' worth: 15.20.
   - 14.45 is 3.3% above that.
   - 137,701 = 540 × 255 + 1.
   - Lesson 5 says "13.4 to 14.25 a second in the middle 40 s of each run" (60 s runs), so "from the middle of longer runs" is accurate.
4. **Closed loop.**
   - 263 finished and 264 admitted in 449 steps.
   - The mixed fraction is 0.171, and 0.171 × 3.42 = 0.587 against 0.586 a step.
   - The other 249 finish after the window.
5. **Section 4 against vLLM 0.35.0.**
   - `hash_block_tokens(parent_block_hash, curr_block_token_ids, extra_keys)` (kv_cache_utils.py L747 to L777) is the chain; the extra keys are LoRA, multimodal and salt, unused here.
   - `free_blocks` lowers `ref_cnt` and queues a block only at 0, unnamed blocks prepended and named ones appended (block_pool.py L838 to L851).
   - `touch` removes a hit from the free queue at `ref_cnt == 0` (L797 to L804).
   - Naming happens in `allocate_slots` before the step (kv_cache_manager.py L685 to L689).
