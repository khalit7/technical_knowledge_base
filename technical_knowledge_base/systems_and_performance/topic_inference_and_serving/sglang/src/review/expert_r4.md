# Lesson 7 expert review v4 (round 4, changes only)

## Errors

1. **Section 4:** "held back for that batch ... the others find it in the next batch."
   - Followers are only sorted to the back of the queue (rankers/lpm.py L33 to L41), so they can still join the same batch.
   - With the default overlap scheduler, batch N+1 is chosen before batch N's result, and its checkpoint, is processed (scheduler.py L2526 to L2545; environ.py L805).
   - So a follower can enter N+1 before the leader's prompt is in the tree, and recompute it.
   - **Fix:** "moved to the back of the queue; the leader's prompt enters the tree when its batch's result is processed, after the next batch is chosen". Section 2's "right after its prefill batch" should say the same.
2. **Section 2 aside:** "insert (L514) adds a finished request's tokens" is stale. Requests are inserted after prefill and again at finish (base_prefix_cache.py L594).
3. **Section 2 figure, steps 3 to 5:** turn 2 is drawn as one node, "110 + 7 answer". It should be a 110-token node with the 7-token answer added as a child at finish. While it runs (step 4), the answer is not in the tree yet.
4. **Section 7 aside:** "types.rs L758, with no reason given". L757 gives one: "Indexer prefix scans are truncated, so use an absolute token floor."
5. **Section 1:** "14.3 GiB, that is 15.4 GB: all of them".
   - 14.3 GiB is the loader's memory use. The weights alone are 7,615,616,512 × 2 = 15.23 GB, or 14.19 GiB (numbers.json).
   - **Fix:** "15.2 GB (14.2 GiB; the loader reports 14.3 GiB used)".

## Doubtful but defensible

- **"About half of the 6.3 ms":**
  - The 0.099 ms is a near-full-batch fit on FlashAttention 2.
  - In a prompt-bound step, 28 extra tokens cost about 28/512 × 30 = 1.6 ms.
  - "A quarter to a half" is safer.
  - In the aside, "the rest" needs a capital letter.
- **"read the same weights per step":** the two engines run different numbers of steps; "the same work" is enough.

## Checked and correct

- **The Rust core** (UnifiedRadixCache with RustUnifiedTreeCore, environ.py L862 and the logs):
  - It inserts [cache_protected_len, up_to).
  - The insert splits the node where a match ends inside it (unified_tree_core.rs L2173), and the commit step adds a new leaf for the rest (L2350 to L2380).
  - So the answer becomes a child node, without its last token.
- **The count** (expert_l7/r4_check.py): 1,059; 978; 1,989.
- **vLLM:** 383 ms, 11.86 gaps, 389 ms and 130.2 ms, 3,317 against 3,251 tokens/s and 1,119 ms all match their runs.
- **0.772:** the reserve is 7.26 GiB, so "mostly set by" the chunk holds.
- **Section 4:** "at least 64" is right, and dfs-weight has no fallback flag.
- **Section 7:** the gate counts matched tokens (cache_aware.rs L236). The caveat about requests sent before A's events arrive and the rename are right.
- **The rest:** the Further reading line, "close", the 100 ms threshold and the 256-user link are all right.
