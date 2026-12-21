# Cold read, lesson 4 (text_v6): the KV cache in pages

Reader: a PyTorch ML engineer who knows only the hardware lesson 0 summary and inference lessons 0 to 3's summaries. I checked the arithmetic as I read. Every number I recomputed matches: 56, 13.3%, 291, 307 and 308, 92, 403, 18.6%, 1.7 s, 0.52 s, 9.17x, 5.67x, 93.4% and 97.5%, 786 users, 1.5 ms, 4 ms, 3,712 and 3,840.

## Opening (Where we are, the puzzle, setup, the desk card)

1. LOST AT: none that stops me. The densest spot is main line (2): "With the cap lifted to 512 (a larger cap keeps more memory for activations and buffers, so the room shrinks to 224,256 tokens), 291 requests of 768 tokens run together untouched; the 292nd forces vLLM to preempt one." It is three new facts in one sentence, and "untouched" (meaning not preempted) is only clear later. In the desk card's main line, "Its weights take 14.28 GiB" sits beside the 14.14 GB I learned in lessons 0 to 3; the reconciliation is in the aside, so I can read on, but the main line gives no hint that the two numbers agree.
2. UNEXPLAINED: "activations and buffers" (why a larger batch cap reserves more of them); "untouched"; "Timings rough"; "each repeat sends 20 of them with 1 user or 128 with 16 users" (251 questions, but a repeat sends 20: which 20?). In the aside: "measure_kv_cache_bytes, blocks_within and physical_bytes_for in v1/worker/extensible_kv_cache.py"; "0.05 GiB already committed to the cache"; "Mapped per layer in 2 MiB pieces of 16 blocks" (why 2 MiB pieces? This is why 3,703 blocks become 3,696); "the 1.02 GiB input table" (I assume the token embedding, but the page never says "embedding"); "the log's 0.10 GiB more"; "0.18 GiB more outside the cache"; "the warm-up step it measures them on samples a token for as many requests as the cap allows".
3. EXPLAIN BACK: The desk is the 7B in bf16 on one RTX 5090 under vLLM 0.35.0. After its weights (14.28 GiB) and working memory, vLLM keeps 12.63 GiB as cache room: 236,544 tokens at 56 KiB each, in 3,696 blocks of 64 tokens. The lesson asks three things: why reserving room for the longest answer would fit only 56 chat requests when the desk ran 64 with the cache at most 12.5% full; why exactly 291 requests of 768 tokens fit at a cap of 512 and the 292nd is preempted; and why a shared 2,048-token system prompt makes the first token 9.17 times sooner. Its six ideas are fragmentation, paging, capacity, preemption, prefix caching and eviction.
4. QUESTIONS:
   - "a larger cap keeps more memory for activations and buffers": why does allowing more requests per step cost activation memory up front, before they run? (The aside half-answers: warm-up samples a token for as many requests as the cap allows.)
   - "filled at most 12.5% of the room": if 64 users used only 12.5%, could the desk have run 8 times as many? What actually limits chat users on the desk?
   - "left unset, vLLM 0.35 would size the cache from all the memory still free after start-up": then why set 0.9, and what is the other 10% for?
5. MISCONCEPTION: that 12.5% full means the desk has room for about 500 chat users. Section 2 gives about 403 by memory, and the cap of 256 stops it before that.
6. FOLLOW: 4 (main line); the aside is 2 for a newcomer (code paths and unexplained small terms).

## 1. Fragmentation: what does reserving room for each request cost?

1. LOST AT: none in the main line. A small stumble: "once the answers are complete, all of it internal (room for tokens that never came); while an answer is still being written, the room for its tokens still to come is reserved, and the share holding keys and values is lower still." I have to work out that "reserved" turns into "internal" when an answer ends early, so the two kinds are one room seen at two times.
2. UNEXPLAINED: "Orca (OSDI 2022)" is only half known: lesson 3 named it for the terms iteration-level scheduling and selective batching, not as a cache design. "OSDI", "SOSP" (conference names; harmless). In the figure: "Pages of 64 tokens (section 2)", a toggle that refers forward.
3. EXPLAIN BACK: The simplest cache gives each request one contiguous piece of memory. Growing it later means copying, and the answer's length is unknown, so it reserves prompt plus max_tokens from the start. On the chat workload that is about 4,153 tokens reserved per request against 554 used: 13.3% holds keys and values, 86.7% is fragmentation (reserved or internal), and the room would hold only 56 requests. External fragmentation (gaps too small for a newcomer) adds to it. The vLLM paper measured 20.4% to 38.2% useful on its reimplementation of Orca. A full cache under reservation is mostly promises.
4. QUESTIONS:
   - "growing it later means copying it": why not grow by copying now and then, as a Python list or std::vector does (double the piece when full)? What would the copies cost?
   - "the share holding keys and values is lower still": how much lower over a request's life? The 13.3% is the best case, at the end.
   - "The desk, which does not reserve, ran all 64 users at once": if it does not reserve, what stops it from running out mid-answer? (Answered only in section 4.)
5. MISCONCEPTION: that the 13.3% and the 56 were measured on a reserving server. The page does say they were computed, but only in the paragraph after the numbers.
6. FOLLOW: 5.

## 2. Paging: how does vLLM stop the waste?

1. LOST AT (main line): "Then the same 192 MiB of cache with pages unlimited:". The page never says where 192 MiB comes from (16 x 1,024 x 12 KiB for the 0.5B; I had to compute it from lesson 1's 12 KiB). "pages unlimited" is ambiguous: no cap on running requests? no cap on blocks? The paragraph after the table then packs three results together: the gain, a quarter-memory run that loses to the slots, and 205 of 256 answers changed. The quarter-memory comparison (paged with a quarter of the memory against slots with all of it) seems to undercut the section's claim, and I have to stop and work out what it is meant to teach: admitting on the prompt alone needs preemption.
2. UNEXPLAINED: "192 MiB"; "pages unlimited"; how the toy's requests were sent (all 256 at time zero? That would explain a 23.6 s median first token, but the page does not say so); "Virtual memory" (a page name, with OS paging assumed known; not needed); "PyTorch 2.14" (fine). In the aside: "self.tables.gather(1, (p // bs)[:, None])[:, 0]" is readable for me; "the attention mask then hides" (fine); "paged_engine.py" admission rule (given).
3. EXPLAIN BACK: Paging cuts the room into equal blocks of 64 tokens and gives a request a new block, from anywhere, only when its last one fills. A block table per request maps position p to block table[p // 64], offset p % 64, so the blocks need not be adjacent. The only waste is the unfilled rest of each last block: 5.7% on chat, so 94.3% of the room holds keys and values and about 403 chat requests would fit. Equal blocks also remove external fragmentation. Full blocks get a hash name for later reuse. On the toy, paging is exact (the control's 256 answers are identical) and, in the same memory, runs 2.3 times as many requests, with 1.6 times the tokens and a 27 times sooner median first token, at the cost of preemptions.
4. QUESTIONS:
   - "The attention kernel reads each request's keys and values through its table, so the blocks need not be next to each other.": does reading scattered blocks make attention slower than one contiguous array, and by how much? The block-size aside says small blocks mean "small, scattered reads" but gives no measured cost at 64.
   - "each block that fills, of prompt or answer tokens, gets a name": why name answer blocks? Who would ever share an answer? (Multi-turn chat is my guess; the page does not say.)
   - "the toy admits a request on its prompt alone": does vLLM admit on the prompt alone too? Section 4 implies it does, but this is where I want to know.
   - "205 of the 256 differed from the slots' answers": should that worry me in production? Is it the same 80% rate on vLLM?
5. MISCONCEPTION: that paging alone guarantees more throughput. The main line says otherwise (the quarter-memory run), but it is buried. A second risk: thinking blocks are handed out per layer separately rather than one block covering all 28 layers (the aside says 3.5 MiB across 28 layers, but the main line never says so).
6. FOLLOW: 3 (the stepper and the definition are 5; the toy measurement paragraph pulls it down).

## 3. KV cache capacity: how many requests fit?

1. LOST AT: none in the main line. The "Where freed blocks go" paragraph is about reuse, not capacity: named blocks, the back and front of a queue, last block first. Its purpose ("a request whose tokens match a named block's name takes that block back") depends on prefix caching, which is not taught until section 5. I follow the mechanics but not why I need them here.
2. UNEXPLAINED: "sliding-window attention" (a clause is given; tangential); "lesson 1 printed 308" (not in my lesson 1 summary); "fp8" (defined); "split across the 8, each card holds its share of every layer's KV heads" (tensor-parallel serving, given only as a clause); "1.05-billion-parameter input table" (again, the embedding?); "working memory ignored".
3. EXPLAIN BACK: Capacity is usable blocks divided by the blocks a request needs, ceil((prompt + answer − 1) ÷ 64), because the last token is never fed back. vLLM holds back one null block, so at the cap of 512 there are 3,503 usable blocks: 3,503 ÷ 12 = 291 requests of 768 tokens, and every larger wave preempted exactly N − 291. At the default room the rule gives 307, but the cap of 256 is reached first; chat requests (9.2 blocks on average) would fit about 403. Freed blocks keep their contents in a free queue (named at the back, last block first; unnamed at the front); new blocks come from the front, and a name match pulls a block out from anywhere.
4. QUESTIONS:
   - "Memory, not compute, decides how many users fit.": at the desk's default settings, the cap of 256 decides first for both workloads shown, and lesson 3 said compute is the limit past about 155. So when does memory decide in practice: long contexts, bigger models?
   - "the same room holds about 403": chat requests are at different points of their answers, so more than 403 could run at once on average. Is 403 a floor, the steady state, or the worst case?
   - "The cache also saves memory" (section 5) against this section's formula: do shared prefix blocks raise capacity, and should the formula count them once?
5. MISCONCEPTION: that "Memory, not compute, decides" means the desk's chat service is memory-limited. On the desk it is cap-limited (403 > 256).
6. FOLLOW: 4.

## 4. Preemption: what happens when the room runs out?

1. LOST AT (main line): "in the wave of 292 about 54 steps (the requests were admitted up to 10 steps apart, so the first ones finish that long after it is preempted) at about 31 ms (late steps took longer than early ones, about 26 ms), about 1.7 s". "that long" reads as 10 steps, not 54. Where 54 comes from (preempted near step 650, the first ones finish at 704) is only in the aside. "about 26 ms" is unclear: early steps' time? an average? I have to open the aside to follow the main line's own arithmetic.
2. UNEXPLAINED: "first-come-first-served", "priority policy" (aside; lesson 5 forward); "_preempt_request", "schedule()" (code names); "its CUDA graphs come in steps of 16 above 256" (I know CUDA graphs from the hardware course, but not that they are recorded for fixed batch sizes and a batch is padded up to the next one); "FlashInfer"; "swapping" (defined in a clause); "the steps (late steps took longer...)".
3. EXPLAIN BACK: When a running request needs a block and none is free, vLLM frees every block of the newest running request and puts it at the front of the waiting queue. Later a prefill over its prompt and its written tokens rebuilds whatever of its cache was taken, and with prefix caching its still-named blocks are reused. Its user sees the answer stop for seconds (1.8 s at 292, 2.8 s median at 320, 6.2 s at 384). The pause is mostly waiting for other requests to free blocks, not recomputing. The whole wave also loses throughput (2.3% at 292, 9.5% at 384), and lesson 3's loop with the cap at 512 lost 17.5% with a 9.7 s worst gap. Swapping to the CPU would not shorten the wait, and vLLM 0.35 only recomputes. fp8 keys and values double the room (1.87x measured).
4. QUESTIONS:
   - "Every request starts, and the caches grow by one token a step until the blocks run out": why does vLLM admit the 292nd request when the arithmetic says 291 fit? (Because the answer length is unknown, I infer, but the page does not say so here.) Could it keep a few blocks of headroom per request instead?
   - "Above capacity, a bigger batch does not give more tokens per second; it gives preemptions.": for the user, which is worse: waiting in the queue before the first token (cap 256) or a seconds-long pause mid-answer (cap 512)? How should I choose the cap?
   - "picks the last request of its running list": with an older request that is nearly done and a newer one that has just started, is newest always the cheapest to evict?
5. MISCONCEPTION: that the pause is the time to recompute the cache, so swapping or faster prefill would fix it. The page says otherwise, but that is easy to miss if the aside is skipped.
6. FOLLOW: 3.

## 5. Prefix caching: can requests share a cache?

1. LOST AT (main line): "which is exactly when its keys and values are the same: a key depends on every earlier token of the request." From the transformer page, a key is the token's hidden state times W_K. In layer 0 that depends only on the token and its position, so I would have to work out myself that from layer 1 on, the hidden state has attended to every earlier token. This is stated without its reason.
2. UNEXPLAINED: "SHA-256" (named only; fine); "hex digits" in the figure; "<|im_start|>system" (role markers are known from lesson 0's template); "hit rate" (in an aside title before it is defined in the aside); "V3 and R1" (DeepSeek's models, not introduced); "KV cache on disk"; "radix tree" (given a clause).
3. EXPLAIN BACK: A full block is named by a hash of the previous block's name and its own 64 tokens, so a name matches only if the whole prefix up to it matches. Blocks are kept after their request ends, and a request whose prompt starts the same way points its table at them and computes only the rest. On the shared 2,048-token system prompt, prefill drops from about 2,084 tokens to about 36: first token 9.17 times sooner at 1 user, and 5.67 times the requests per second at 16 users, because decode steps no longer share long prefills. Shared blocks are stored once. Put what is shared first: a date near the start breaks every name in the chain. Only full blocks count, so the 8 leftover shared tokens are recomputed.
4. QUESTIONS:
   - "from then on it can be shared, even by requests running at the same time": if 16 requests with the same prompt arrive together, before the first one's blocks are full, do they all compute the prompt? The hit-rate aside (127/128) suggests they do not; how?
   - "every question after the first finds the first 32 blocks (2,048 tokens) already computed": is an answer from cached blocks identical to one from a recomputed prefill, given lesson 2's batch invariance?
   - "56.3% of all input tokens ... were served from its KV cache on disk": how can reading from disk beat recomputing? (Section 6's offloading aside gives the PCIe version of the argument, but not disk speeds.)
5. MISCONCEPTION: that a prompt sharing a long common substring anywhere (for example a manual pasted after a user-specific line) gets a hit. Only a shared start counts; the page says so, but the habit of thinking "same text, same cache" is strong.
6. FOLLOW: 4.

## 6. Eviction: how long does a cached prefix stay?

1. LOST AT: none in the main line. "it lasted about one cache's worth of new blocks (3,695 usable), as the queue predicts" sits beside a measured survival of 3,712 > 3,695; the reason is in an aside, so the main line just says "about".
2. UNEXPLAINED: "doubly linked list", "touch", "kv_cache_utils.py" (aside code names; I know linked lists); "--kv-offloading-size"; "os.memfd_create"; "a cache shared by many servers".
3. EXPLAIN BACK: Eviction erases a free block's name when the front of the free queue reaches it and the block is handed out again. A hit sends a block to the back again when its requests end, so the order is least recently used. On the desk a cached system prompt survived fillers that handed out up to 3,712 blocks and was gone at 3,840, about one room's worth of new blocks. The cache-use gauge peaked at 57%, because it counts only blocks held by running requests, so how full the cache looks says nothing about how long a prefix stays. Keeping copies in CPU memory (offloading) would bring 112 MiB back in about 4 ms against 126 ms of recompute, but it was not measured.
4. QUESTIONS:
   - "a prefix's life is measured in blocks handed out since its last use": in seconds, at the desk's real load, how long is that? How do I convert blocks handed out per second into a lifetime for my system prompt?
   - "cached blocks are evicted least recently used (LRU) first": can I pin a hot system prompt so it is never evicted? Why LRU rather than by how often a prefix is hit?
   - "No filler size gave a partial hit" (aside): since a request's blocks enter last block first, would a prefix normally be eaten from its end, so that a partial hit is the usual case under steady traffic?
5. MISCONCEPTION: that a cached prefix is kept or dropped as a whole. Blocks go one at a time from the prefix's end; the all-or-nothing result here came from this experiment's layout.
6. FOLLOW: 4.

## Summary for later

- Consistent with the sections. Two points a newcomer would trip on: "Memory, not compute, decides how many users fit." is repeated as the slogan, while on the desk the cap of 256 decides first (see section 3). The terms table lists "fp8 KV cache, offloading", which were taught only in asides. "What is still open" introduces a new claim without support ("A long document's prompt ... freezes every other answer for a moment"); as a pointer to lesson 5 it is fine.
- FOLLOW: 5.

## The three places most likely to make a newcomer give up

1. Section 2, the toy measurement paragraph after the table (main line). Three results are packed together: an unexplained 192 MiB and "pages unlimited", then a quarter-memory run that seems to contradict the section, then 205 of 256 answers changing. It is the first place the lesson stops feeling like a clean story.
2. Section 4, the pause arithmetic in the main line: "about 54 steps (the requests were admitted up to 10 steps apart, so the first ones finish that long after it is preempted) at about 31 ms (late steps took longer than early ones, about 26 ms)". The parentheticals point to the wrong number, and only the aside makes 54 add up.
3. Section 3, "Where freed blocks go". Queue ordering for named blocks arrives in the capacity section, before prefix caching has shown why a freed block's contents would ever be wanted. Close behind: the opening puzzle paragraph's density (three measured puzzles in one paragraph, with the cap-512 room shrink in a parenthesis).

## The single change that would help most

Rewrite section 2's toy result as one claim with its two numbers. "In the same 192 MiB (16 x 1,024 positions x 12 KiB, the 0.5B's cache per token), all 256 requests sent at once, paging ran 2.3 times as many requests and made 1.6 times the tokens; the cache is exact." Then add one sentence that sets up section 4: "Because it admits on the prompt alone, it sometimes runs out and must preempt." Move the quarter-memory run and the 205 changed answers into the aside.
