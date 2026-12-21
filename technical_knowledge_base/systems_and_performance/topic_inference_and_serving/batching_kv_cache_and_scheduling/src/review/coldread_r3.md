# Cold read, lesson 4 (text_v3): Paged KV cache, capacity, preemption, prefix caching

Reader: knows only hw0, inf0, inf1, inf2, inf3 summaries.

## Where we are (and the setup paragraphs)

1. LOST AT: None in the main line. The nearest snag: "256 real chat questions: 57 prompt tokens and 498 answer tokens on average, 554 in all before rounding": 57 + 498 = 555, so "554 before rounding" reads backwards at first (it means the unrounded averages sum to 554). The reader also takes on trust "which it hands out in blocks of 64 tokens' room each (lesson 1 named them ...)": lesson 1's summary never mentions blocks, but section 2 is promised.
2. UNEXPLAINED: "blocks of 64 tokens' room" (deferred to section 2; "lesson 1 named them" is not in my lesson 1); "its working memory" (what is in it?); "FlashAttention 2" (only "the attention kernel vLLM picks"); "OpenAssistant dataset (oasst1)" (fine as a source name); "prefix caching on ... it keeps finished requests' caches for reuse" (deferred to section 5).
3. EXPLAIN BACK: The desk is the 7B in bf16 on one RTX 5090 under vLLM 0.35.0; each token leaves a key and a value per layer, 56 KiB per token, and vLLM sets aside 12.63 GiB (236,544 tokens) for them at start-up. Lesson 3 showed batching many requests, and that lifting the cap to 512 made caches outgrow the room and vLLM preempt, losing 17.5% of tokens per second. This lesson asks where each cache lives, how much room a request holds, and what happens when room runs out, starting from three measurements: reserving 4,096 answer tokens would fit only 56 chat requests yet 64 ran using at most 12.5% of the room; 291 requests of 768 tokens fit untouched and the 292nd is preempted; a shared 2,048-token system prompt makes later first tokens 9.17 times sooner.
4. QUESTIONS:
   - "yet the desk ran 64 at once and filled at most 12.5% of the room": if 87% of the room stayed empty, why stop at 64 users? (answered only implicitly: 64 is the workload's user count).
   - "vLLM then keeps more working memory, so the room shrinks": why should a batch cap change how much memory the model needs?
   - "the first token of a later request arrives in 15.5 ms instead of 142 ms": does reusing another request's cache give exactly the same answer?
5. MISCONCEPTION: that the 12.63 GiB is "the KV cache" of one request, or that vLLM pre-reserves 4,096 tokens per request (the first measurement is a hypothetical, easy to misread as what vLLM does).
6. FOLLOW: 4

## Figure: The desk (memory accounting)

1. LOST AT (figure caption): "vLLM had 15.04 GiB in use (31.36 GiB less the 15.67 GiB its log reports free, less the 0.65 GiB that was not free when it started)": what held 0.65 GiB before vLLM started? Why subtract it? The reader must reverse-engineer the arithmetic.
2. UNEXPLAINED: "0.65 GiB that was not free when it started"; "its buffers"; "0.57 GiB for the activations of its largest step" (which step is largest?); "plus 0.10 GiB the log counts with it"; "the 1.09 GB input table, which a step only looks up" (presumably the token embedding; "input table" is never named as such).
3. EXPLAIN BACK: 90% of the 31.36 GiB card is 28.22 GiB. Subtract what vLLM holds after loading and warm-up (15.04 GiB: the 14.28 GiB of weights plus buffers and CUDA graphs) and 0.57 GiB for activations, and about 12.6 GiB remains: the cache room, 3,696 blocks. The 14.28 GiB counts the whole model including the input table, which earlier lessons' 14.14 GB per step leaves out because a step only looks it up.
4. QUESTIONS: "less the 0.65 GiB that was not free when it started": is this another process, the CUDA context, or something I would see on a datacenter card too? "It also keeps 0.57 GiB for the activations of its largest step": how does vLLM know its largest step?
5. MISCONCEPTION: that --gpu-memory-utilization 0.9 means the cache gets 90% of the card.
6. FOLLOW: 3 (arithmetic checks, but the reader cannot tell what each subtracted piece is).

## 1 Fragmentation: what does reserving room for each request cost?

1. LOST AT (main line, soft): "A request's keys and values are read by every later step of the same request, so the simplest cache gives each request one contiguous piece of memory": the "so" does not follow; why must the keys be contiguous? (Section 2 later implies that an ordinary attention kernel expects them side by side, but here it is unstated.) Second snag: "The vLLM paper's authors reimplemented Orca (OSDI 2022) with three rules for how much room to reserve": what three rules, and does Orca reserve contiguous memory? (Orca is known from lesson 3 only as a scheduling idea.)
2. UNEXPLAINED: "the three rules" of the Orca reimplementation; "The arithmetic accounts for all of it" (all of what: the 86.7%? the 56 versus 64?); "max_tokens" as what the server reserves (known from lesson 2 as a length cap, fine); the figure's "Pages of 64 tokens (section 2)" toggle, used before pages are taught.
3. EXPLAIN BACK: Fragmentation is memory set aside that holds nothing useful: reserved (for answer tokens not written yet), internal (for tokens that never come because the answer ended early) and external (gaps between requests too small for the next one). A server that gives each request one contiguous piece must reserve prompt plus max_tokens, because it does not know the answer length. On the chat workload that is about 4,153 tokens reserved per request for 554 used: 13.3% holds keys and values, 86.7% is waste, and only 56 requests fit, where the desk, which does not reserve, ran 64 with its cache never above 12.5% full. Lowering the limit helps only partly (46% used at 1,024, cutting off 11 answers).
4. QUESTIONS:
   - "so it reserves prompt plus that maximum when the request starts": why not start small and grow the piece by copying it to a bigger one when it fills, as a Python list or std::vector does?
   - "The server does not know how long the answer will be, only the most it may be": could it predict the length (or use the distribution of past answers) instead of the maximum?
   - "External fragmentation adds to this whenever requests of different sizes come and go" (aside): how big is the external share on this workload? Only reserved and internal are measured.
5. MISCONCEPTION: that "reserved" and "internal" are the same waste, or that the 86.7% is mostly external fragmentation (gaps), when it is almost all unused reserved answer room.
6. FOLLOW: 4

## 2 Paging: how does vLLM stop the waste?

1. LOST AT (main line, soft): "The cost: the toy admits a request on its prompt alone, so its requests later outgrew the blocks and it preempted 488 times (section 4), and with a quarter of the memory it did worse than the slots (the aside below)." Preemption has only been glossed ("take caches away and rebuild them later"), and "did worse than the slots": slots with which memory, the full 192 MiB or also a quarter? The aside compares 1,112 tokens/s (64 blocks) with the slots' 1,730 (192 MiB), which is not a like-for-like comparison unless the reader misreads it.
2. UNEXPLAINED: "PagedAttention" (named only); "its 3,695 usable blocks, section 3" (I saw 3,696; the missing one is explained later); "Virtual memory" pages and page tables (an analogy to an OS idea an ML engineer may not know; optional); "192 MiB of cache" (derivable: 16,384 positions × 12 KiB, but not shown); "PyTorch 2.14"; in the aside: "nb", "laid end to end per request" (the elided step), "padded with block 0, whose positions the attention mask then hides"; "DEFAULT_BLOCK_SIZE".
3. EXPLAIN BACK: Paging cuts the cache room into equal blocks of 64 tokens and gives a request a new block, from anywhere, only when its last one is full; a block table lists each request's blocks in order, and position p lives in block table[p // 64] at offset p % 64, which the attention kernel follows so blocks need not be adjacent. Nothing is reserved, so the only waste is the unfilled part of each last block: 94.3% of the room holds keys and values on the chat workload and about 403 chat requests would fit instead of 56; equal blocks also remove external gaps. On the toy, a paged cache gives identical answers when batches match, and with the same 192 MiB ran 2.3 times as many requests, 1.6 times the tokens per second and first tokens 27 times sooner, at the price of 488 preemptions because it admits on the prompt alone. 205 answers changed because the batches differed (lesson 2's batch invariance), not because the cache is inexact.
4. QUESTIONS:
   - "The attention kernel reads each request's keys and values through its table, so the blocks need not be next to each other": does reading scattered blocks make attention slower than a contiguous slot, and by how much on the desk?
   - "the toy admits a request on its prompt alone": does vLLM admit the same way, and if so why not admit only when there is room for some growth?
   - "64 is vLLM 0.35's default ... the cost of other sizes was not measured on the desk" (aside): would a datacenter card or a bigger model want a different size?
5. MISCONCEPTION: that the 205 changed answers mean paging is approximate (the control rules it out, but a skimmer reading the table may take away "pages change answers").
6. FOLLOW: 4

## 3 KV cache capacity: how many requests fit?

1. LOST AT (main line): "vLLM keeps 1.04 GiB for activations instead of 0.57, 0.47 GiB more, because the trial step it measures them on samples a token for as many requests as the cap allows." What trial step? Why does sampling a token per request need half a gigabyte (the reader is not told that this is the logits, 152,064 scores per row, and the sampler's buffers)? Immediately after: "Its memory outside PyTorch also grew by 0.16 GiB (14.53 to 14.69 GiB with the weights)": "memory outside PyTorch" is unexplained, and 14.53 GiB matches neither the 15.04 nor the 14.28 GiB of the desk figure.
2. UNEXPLAINED: "trial step", "samples a token for as many requests as the cap allows", "memory outside PyTorch", "14.53 to 14.69 GiB"; "null block ... that block-table entries point to when they stand for no real block" (when would an entry stand for no real block?); "lesson 1's 308 was that division" (not in my lesson 1 summary); "A full block also keeps a name computed from its tokens" (a name, before prefix caching exists; deferred to section 5); "partly filled last blocks, which no one can reuse"; AT SCALE: "fp8", "H200", "the 1.05-billion-parameter input table is stored in fp8 or bf16".
3. EXPLAIN BACK: Capacity is how many requests' caches fit at once: usable blocks divided by blocks per request, where a request of n tokens needs n − 1 positions rounded up to blocks, because the last token is never fed back. With the cap at 512 the room shrinks to 3,504 blocks (3,503 usable after the held-back null block), so 768-token requests (12 blocks) fit 291 at once; measured, 291 ran untouched and every larger wave preempted exactly N − 291. With mixed lengths the number that fits changes from step to step, since each request holds only what it has written. A freed block keeps its contents, and full ones keep a name; vLLM hands out unnamed blocks first and named ones oldest-freed first, so a freed block can be reused until it is handed out again.
4. QUESTIONS:
   - "Memory, not compute, decides how many users fit.": lesson 3 said the batch cap (256) and the compute roof (about 155 requests) limit a batch; at the default cap this lesson itself says the cap stops the batch first. Which limit wins when?
   - "A request whose answer is not known yet holds only what it has written so far, so the number that fits changes from step to step": then how does vLLM decide how many to admit, given it cannot know the future need?
   - "the remaining memory holds about 6.4 million tokens of cache" (AT SCALE): can eight GPUs' memories be used as one pool for one model's cache? Nothing so far says how a model is spread across GPUs.
5. MISCONCEPTION: that capacity is a fixed number for a server (e.g. "403 users"), rather than a property of the workload's lengths at a moment; or that the "name" paragraph is about capacity rather than prefix caching.
6. FOLLOW: 3 (the rule and its measurement are crisp; the start-up accounting and the freed-block paragraph are heavy and out of place).

## 4 Preemption: what happens when the room runs out?

1. LOST AT (main line): "Do not compare these waves with the wave of 256: from 256 to 280 requests the time per token rose from 23.4 ms to 28.3 ms with nothing preempted." The reader has just seen the wave of 256 make 10,490 tokens/s against 9,671 for 291, fewer tokens per second with more users and no preemption, which contradicts lesson 3's "more users, more tokens per second"; the page explains part of it and says "The rest was not explained (not measured)". Earlier, the pause anatomy ("so the 292 requests reach position 704, where each needs its 12th block, within about 10 steps of one another") is followable but needs pencil and paper.
2. UNEXPLAINED: "the 18,688 prompt tokens" (292 × 64, not shown); "position 704 ... its 12th block" (11 blocks hold positions 0 to 703, not stated); "vLLM's metrics do not count resumed requests' hits"; "0.52 s after the last of the others" against "0.57 s later than the wave of 291" (two close but different numbers for what reads like the same delay); "the priority policy" (aside); "FlashInfer" (aside); "Number formats in silicon" (aside, a page name).
3. EXPLAIN BACK: When a running request needs a block and none is free, vLLM frees all blocks of the most recently started request and puts it at the front of the waiting queue; when room returns, a prefill over its prompt and written tokens rebuilds whatever of its cache was taken, and with prefix caching its untaken full blocks are found by name. Its user sees the answer stop mid-sentence: 1.8 s at 292 requests, 2.8 s median at 320, 6.2 s at 384. In the wave of 292 the pause is the wait for room (63 steps × 29.1 ms until others finish), not recomputing, since its 11 blocks were still intact. The whole wave also loses throughput (2.3% at 292, 9.5% at 384), and a steady loop at cap 512 made 17.5% fewer tokens per second with pauses up to 9.7 s. vLLM recomputes rather than swapping to CPU because swapping would not shorten the wait for room, and an fp8 cache halves bytes per token and removed the preemptions in these runs.
4. QUESTIONS:
   - "Every request starts, and the caches grow by one token a step until the blocks run out": why does vLLM admit requests it will later have to preempt, instead of keeping some blocks spare for growth?
   - "from 256 to 280 requests the time per token rose from 23.4 ms to 28.3 ms with nothing preempted ... The rest was not explained": so is the best operating point below capacity, and how would I find it?
   - "rounding keys and values to 8 bits changes the model's answers slightly; the effect on quality was not measured here" (aside): should I turn fp8 on by default?
5. MISCONCEPTION: that the preempted user's pause is mainly recompute time (the page says the opposite), or that preemption drops the request (addressed by "Tempting, but wrong").
6. FOLLOW: 3

## 5 Prefix caching: can requests share a cache?

1. LOST AT: None in the main line. Minor: "so every question after the first finds the first 32 blocks (2,048 tokens) already computed" may be read as "the system prompt's 2,048 tokens", when the 32 blocks are the first 2,048 of the 2,056 shared tokens (markers included); "about 2,084 tokens" appears in the main line before the aside explains it (2,056 plus a question of about 28).
2. UNEXPLAINED: "about 2,084" (in the main line); "SHA-256" (named, fine); "radix tree" (aside, glossed); "its KV cache on disk" (AT SCALE: how a GPU cache goes to disk is not said until section 6's aside).
3. EXPLAIN BACK: Prefix caching names each full block by its content and keeps it after its request ends; a later request whose prompt starts with the same tokens points its block table at those blocks and computes only the rest. A block's name is a hash of the previous block's name and its own 64 token ids, so it matches only if every earlier token matches, exactly when its keys and values are the same. On the shared prompt workload the first token came 9.17 times sooner at 1 user and 8.62 times at 16, and requests per second rose 5.67 times at 16 users, partly because other requests' decode steps no longer share steps with long prefills; the shared blocks are also stored once. Prompts should put shared text first: a date near the start changes every block's name.
4. QUESTIONS:
   - "a request whose prompt begins with the same tokens points its block table at those blocks": is the answer with a cache hit token-for-token the same as without (the keys were computed in a different batch, which lesson 2 says can flip a near-tie)?
   - "1 user, cache on ... 3.08 (1.37×)" against "15.5 ms (9.17× sooner)": why does a 9-times faster first token give only 1.37 times the requests? (derivable from 32 decode steps of about 9.7 ms, but not said).
   - "keep it in memory after its request ends": can two different users see each other's cached prefixes, and does that matter?
5. MISCONCEPTION: that the prefix cache caches answers, or matches any shared stretch of text anywhere in the prompt (it only matches from the start, in whole blocks).
6. FOLLOW: 5

## 6 Eviction: how long does a cached prefix stay?

1. LOST AT (main line, soft): "Because vLLM hands out unnamed free blocks first, and named ones in the order they were freed (section 3), cached blocks are evicted least recently used (LRU) first." Ordered by when freed is LRU only if a hit renews the block, which only the aside says ("being used renews it"). Reason given in an aside, so it counts, but the main line asserts it.
2. UNEXPLAINED: "random requests" (random token ids, so no shared prefix: implied, not said); "two filler requests, a band" (32 blocks = 2 × 16, not shown); "os.memfd_create" and "this Python build" (aside); "--kv-offloading-size" (aside).
3. EXPLAIN BACK: Eviction erases a cached block's name so its memory can be given to another request; because free blocks are handed out unnamed first and then oldest-freed first, eviction is least recently used. Measured: a cached system prompt survived fillers handing out up to 3,712 new blocks and was gone after 3,840, about one room (3,695 usable), and never partly. Meanwhile vLLM's cache-use gauge peaked at 57% because the token budget kept only about 128 filler requests running at once; cached blocks of finished requests count as free, so the gauge does not show whether a prefix will survive. The measure of a prefix's life is the blocks handed out since its last use.
4. QUESTIONS:
   - "A cached prefix lives until enough new blocks have been handed out after its last use": in a busy service, how many seconds is that, and can I pin a popular system prompt so it never leaves?
   - "The gauge counts cached blocks of finished requests as free, because they are": what metric should I watch instead to know my prefixes are being evicted (the hit rate)?
   - "Larger and slower tiers ... let a service keep prefixes for hours" (aside): is the copy back from such a tier fast enough to beat recomputing for long prompts on a datacenter card?
5. MISCONCEPTION: that a cache-use gauge well below 100% means cached prefixes are safe, or that eviction is time-based (it is driven by blocks handed out). The page addresses the first directly.
6. FOLLOW: 4

## Summary for later

1. LOST AT: None.
2. UNEXPLAINED: None new ("Advanced tab" is a site feature).
3. EXPLAIN BACK: The summary restates the six ideas with their numbers: reserving wastes 86.7%; pages of 64 leave 94.3% used; capacity is usable blocks over blocks per request (291 at cap 512, about 403 chat requests); preemption frees the newest request and costs its user seconds mid-answer; prefix caching reuses full, hash-chained blocks (9.17 times sooner first token); eviction is LRU and a prefix lasts about one room of new blocks regardless of how full the cache looks. It gives the formulas and term table, and points to lesson 5 on scheduling and per-user latency.
4. QUESTIONS: "Memory, not compute, decides how many users fit.": true for these lengths on this card, but the same lesson shows the cap stopping the batch first at the default; a learner wants the rule for which limit binds.
5. MISCONCEPTION: taking "about 403 chat requests" as a server's capacity, when it holds only for complete answers of average length.
6. FOLLOW: 5

## The three places most likely to make a newcomer give up

1. Section 3, the paragraph on why raising the cap shrinks the room ("the trial step it measures them on samples a token...", "memory outside PyTorch also grew by 0.16 GiB (14.53 to 14.69 GiB with the weights)", the null block), followed by "What happens to a freed block" (names and free-queue order) before prefix caching or eviction has been taught. Two dense paragraphs of start-up-log accounting and forward-referenced machinery sit between the clean rule and its clean measurement.
2. Section 4, "The whole wave pays too": a long parenthetical comparing with lesson 3, the 256-user wave making more tokens per second than 291 with nothing preempted, a part-explained and part-"not explained" slowdown from 256 to 280, and 0.52 s versus 0.57 s for what reads like the same delay.
3. The desk figure's memory accounting (31.36 less 15.67 less an unexplained 0.65 GiB, buffers, 0.10 GiB the log counts with the weights, 14.18 against 14.28 against 14.14), met before the lesson has taught anything.

## The single change that would help most

Keep section 3's main line to the rule and its measurement (n − 1 positions rounded up to blocks, usable = blocks − 1, 291 predicted and measured): move the explanation of why the room shrinks at cap 512 into a closed "Why does a bigger cap shrink the room?" aside, and move the "What happens to a freed block" paragraph (names, unnamed-first, oldest-freed-first) into section 6, where eviction is taught, with section 4 needing only one sentence that a preempted request's untaken full blocks keep their names and can be found again.
