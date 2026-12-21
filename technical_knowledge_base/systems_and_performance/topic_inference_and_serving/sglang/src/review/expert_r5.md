# Lesson 7 expert review v5 (round 5, changes only)

## Errors

1. **Section 2 figure, step 3 against step 4.** Step 3 draws turn 2's "its answer, 7 tokens" (marked just inserted), and step 4 then shows the same node as "running (answer not yet in)" with no answer. The figure runs backwards in time. The caption of step 3 says the answer comes "when it finishes", so the drawing contradicts it.
   - **Fix:** drop node a3 from step 3; it first appears in step 5, where it already is.
   - Otherwise the figure renders cleanly: 5 steps, no script errors, and the 110-token node with its answer as a child is correct.

## Doubtful but defensible

- **Section 6, "by the rule, not traced".** This is now traceable from l7_trade_sgl.json, repeat 0 (expert_l7/r5_gaps.py).
  - Every kept-stream gap over 50 ms (15 of them, 73 to 74 ms) contains exactly 2 other prompts' first tokens.
  - The longest gap (142.1 ms, token 22 of the stream sent at 31,899 ms) spans 4 first tokens at 32,195, 32,228, 32,262 and 32,294 ms. Those are 4 single-prompt batches back to back, about 33 ms each.
  - So "about 2" and "about 4, ... in batches back to back" are confirmed. The page could say "traced in repeat 0" instead of "not traced".
  - Small inconsistency: 31 ms a prompt here, 30.0 ms per 512 in the aside.
- **Section 3 citation.** The run used RustUnifiedTreeCore (l7_startup.json), not the Python RadixCache. Page alignment holds there too: unified_radix_cache.py L1966 `page_aligned(self.page_size)` on insert, and page_size is passed to the Rust core (rust_tree_core/adapter.py L581). Cite that alongside, or instead of, radix_cache.py L204. "Not run here" is properly hedged.
- **Section 1, "a fixed allowance".** The allowance is computed from the chunk size and the card, not measured. "Fixed" reads as a constant. "A computed allowance (no trial step)" is more exact.
- **Section 7 quote.** The source line ends with a full stop.

## Checked and correct

- **Items 1 and 2:** followers go to the back and can still join the batch; the leader is inserted when its result is processed; checkpoint runs at prefill and at finish (base_prefix_cache.py L594).
- **Item 4:** types.rs L757 is quoted verbatim.
- **Item 5:** 15.23 GB = 14.19 GiB. No "15.4" remains.
- **Item 6:** "a quarter to a half" holds: 1.64/6.3 and 2.8/6.3.
- **Item 7:** main line and aside agree (7.0, 7.3, 9.37 GiB, 175,512).
- **Item 9:** vLLM's free order is right: `free_blocks(reversed(...))` at single_type_kv_cache_manager.py L740, then `popleft_n` at block_pool.py L696.
- **Items 10 to 14:**
  - dfs-weight counts waiting requests whose match ends in the subtree, heaviest first (base_prefix_cache.py L446).
  - hrrn counts tokens (hrrn.py L31 to L50).
  - "rule 4" is the right rule.
  - Both vLLM rooms are labelled everywhere.
  - Fixed: the capital letter in "The rest", "do the same work" and the prompt-only list.
- **Section 6:** 72.1 and 142 ms match the run's medians (72.12, 141.62).
