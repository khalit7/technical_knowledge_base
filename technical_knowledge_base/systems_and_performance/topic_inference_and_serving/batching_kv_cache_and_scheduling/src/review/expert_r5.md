# Lesson 4 expert review v5 (round 5: changes only)

Diffed v4 against v5 and checked the changes against vLLM 0.35.0's source and l4_startup.json. CPU only. Script: <review dir>/expert_l4/r5_check.py.

## Errors

1. **Desk card aside:** "in GiB ... it is 13.17, and 13.17 + 1.02 (the input table) + 0.10 = 14.28 GiB." The printed terms add up to 14.29. Unrounded, 13.169 + 1.015 = 14.184 (the whole 7B), + 0.10 = 14.28. Fix: "in GiB it is 13.17; with the input table's 1.02 it is the whole 7B's 14.18 GiB (rounding), and the log's 0.10 makes 14.28."

## Doubtful but defensible

- **"3,703 whole blocks" and "3,513":** these shift by up to 2 within the rounding of 12.66 and 12.01 (3,702 to 3,705; 3,512 to 3,515). "About" is safer. The 2 MiB counts are robust.
- **Section 4:** "because nobody took a new block while it waited" is inferred: the other 291 already held their 12th block. Consider "(inferred)".
- **Section 2:** "Full blocks get names" holds with prefix caching on. That is the v1 default and the desk's setting.
- **Section 6 aside:** free_blocks' evict_first flag (connector tiers) is left out. The desk does not use it.

## Checked and correct

- **Block names:** request.update_block_hashes runs on every appended output token and chains the parent hash, so answer blocks are named too.
- **The free queue:**
  - single_type_kv_cache_manager.free frees reversed(blocks).
  - free_blocks prepends unhashed blocks (prepend_n) and appends hashed ones (append_n).
  - touch removes a ref_cnt-0 block from anywhere in the queue.
  - get_new_blocks does popleft_n, then _maybe_evict_cached_block.
  - The four-step list's order, a3, ..., a2, a1, is right.
- **The one-token rebuild:** the cache hit is capped at num_tokens - 1. At 705 tokens, all 11 full blocks hit and one token is recomputed. The steady-loop clause is right.
- **Section 4:** 54 x 31.4 ms = 1.70 s.
- **Section 6:** "about 132" checks: 0.5716 x 3,695 = 2,112 = 132 x 16. The aside matches the code.
- **2 MiB mapping:** blocks_within and physical_bytes_for round each segment up to the driver granule, and _segments gives one segment per layer. Only 28 segments of 128 KiB (16 blocks per 2 MiB) reproduce both 3,696 and 3,504. A K/V split, 56 segments of 64 KiB, would give 3,680 and 3,488. 232 pieces would need 12.69 GiB and 220 would need 12.03, so 231 x 16 and 219 x 16 hold.
- **Weights:** 1.09 GB = 152,064 x 3,584 x 2 B.
- **Opening:** 236,544 / 4,153 = 56.96, so 56. Lesson 1 does introduce 64-token blocks.
- **fp8:** 1.872. 6,560 x 1.75 MiB = 11.21 GiB.
- **H200:** one KV head per layer per card at TP=8.
- **Null block clause:** sound.
