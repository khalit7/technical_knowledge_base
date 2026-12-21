# Lesson 4 expert review v6 (round 6: changes only)

CPU only; script: <review dir>/expert_l4/r6_check.py.

## Error

1. **Section 4:** "about 54 steps (the requests were admitted up to 10 steps apart, so the first ones finish that long after it is preempted)". A 10-step spread does not give 54. The newest needs its 12th block 63 tokens before its end; the first-admitted are 9 to 10 steps ahead, so they finish 63 − 9 = 54 steps later. Fix: "(it needs its 12th block 63 tokens before its answer ends, and the first-admitted requests are about 10 steps ahead of it, so they finish about 54 steps later)".

## Doubtful but defensible

- **Card aside:** the printed terms give 13.17 + 1.02 = 14.19, not 14.18. Keep round 5's "(rounding)".
- **Section 4:** the 26 ms and 31 ms come from the wave of 320, not 292: 25.9 to 26.0 ms at tokens 20 to 120, 31.4 ms at 600 to 700. Say "in the wave of 320".
- **Section 6:** "All the while ... peaked at 57%" reads oddly; suggest "Throughout, ... never passed 57%".
- **Slogan "Memory, not compute, decides how many users fit"** (section 3, summary): too strong for the desk as configured.
  - At the default cap of 256, the cap binds before memory for 768-token requests (307) and for chat requests (about 403).
  - Memory decides only with the cap raised or with long requests (2,500 tokens: 92).
  - Suggest: "Up to the batch cap, memory, not compute, decides how many users fit."
- **Toy:**
  - l4_toy.py queues all 256 requests before t0, so first-token times include queueing; the slots' 23.6 s is mostly waiting.
  - "Pages unlimited" means max_running = 256, the number of requests: in effect no running cap, with admission whenever the free blocks hold the prompt plus one token (196 at most ran at once).
  - It reads like unlimited memory. Suggest: "with the 16-request limit lifted (all 256 queued at once)".

## Checked and correct

- **Section 2:**
  - hash_block_tokens(parent hash, the block's tokens, extra keys); extra keys unused on the desk.
  - Prefix caching is on by default (True).
  - 3,695 / 9.17 = 403.
- **Section 3:**
  - Freeing goes through reversed(blocks); the code's comment says "tail blocks are evicted first".
  - The null block is popped at start and used by the sliding-window and chunked-local managers.
- **Section 1:** the paper: even when the length is "known a priori ... the entire chunk is reserved during the request's lifetime", plus external fragmentation; 20.4% to 38.2%.
- **Card aside:**
  - 14.99, 12.66 (3,703.95 blocks) and 12.63 GiB
  - At a cap of 512: 15.17, 12.01 (3,513.8 blocks), 11.98 GiB and 224,256 tokens
- **Section 6:**
  - 3,712 and 3,840 blocks.
  - The unnamed-last-block explanation fits a queue model: fresh pops are about 15N + 128: 3,608 at 232, 3,728 at 240, against about 3,660 blocks ahead of the prefix.
  - The summary's "after unnamed blocks" is right.
