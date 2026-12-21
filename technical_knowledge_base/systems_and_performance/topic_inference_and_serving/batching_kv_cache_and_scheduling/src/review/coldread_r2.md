# Cold read, lesson 4 (text_v2), as a newcomer who knows only hw0, inf0, inf1, inf2 and inf3

## Where we are (with the lesson's question, setup and goals)

1. LOST AT: main line, "With the cap lifted to 512 (which shrinks the room to 224,256 tokens), 291 requests of 768 tokens run together untouched". Why would a cap on requests per step shrink the memory for caches? Nothing here or earlier says. Section 3 explains it, but nothing here says the explanation is coming. Smaller hiccups come earlier: "blocks of 64 tokens' room each (lesson 1 named them ...)". Lesson 1's summary never mentions blocks, so to this reader they are new here. And "(less than 64 x 554 tokens, 15% ...)" uses 554 where 57 + 498 = 555; the n - 1 rule comes only in section 3.
2. UNEXPLAINED: "blocks of 64 tokens' room" (in the summaries I know, they first appear here); "554" against 57 + 498 = 555; "which shrinks the room to 224,256 tokens"; "FlashAttention 2" (named as "the attention kernel vLLM picks", nothing on what it is or why it matters); "OpenAssistant dataset (oasst1)" (glossed enough); "prefix caching on (vLLM's default ...; section 5)" (forward reference, fine).
3. EXPLAIN BACK: The desk (the 7B on vLLM on one RTX 5090) sets aside 12.63 GiB, 236,544 tokens, for KV caches and hands it out in blocks of 64 tokens. Three measurements frame the lesson. If every chat request reserved its prompt plus 4,096 answer tokens, only 56 would fit, yet the desk ran 64 and stayed under 12.5% full. With the cap at 512, exactly 291 requests of 768 tokens fit before vLLM must preempt. And a shared 2,048-token system prompt makes later requests' first token 9.17 times sooner, because vLLM kept its cache. The lesson will explain where caches live, why reserving wastes, how many fit and what happens when they do not.
4. QUESTIONS:
   - "less than 64 x 554 tokens, 15%, because at any moment the requests are at different points of their answers": if they are at different points, how many could run at once, on average, before the room runs out? Is that number larger than any "fit" count computed later?
   - "(which shrinks the room to 224,256 tokens)": why does a cap on requests per step take memory from the cache?
   - "left unset, vLLM 0.35 would size the cache from all the memory still free after start-up": so is 0.9 a choice that leaves 10% of the card idle? Why would anyone pick it?
5. MISCONCEPTION: "The 236,544 tokens are a fixed property of the card and the model." The intro already shows the number moves with the batch cap, and later with fp8.
6. FOLLOW: 4

## The desk card ("The desk: the service every number in this lesson is measured on")

1. LOST AT: main line, "12.63 GiB after the weights (14.28 GiB: the whole 7B as held in memory, in GiB; lessons 0 to 3's 14.14 GB is the part each step multiplies by, in GB, as lesson 1 reconciles)". Lesson 1's summary contains no such reconciliation. 14.14 GB is about 13.17 GiB, so I cannot tell what the other ~1.1 GiB of the 14.28 is. The card also never gives the card's total memory, so I cannot check that 0.9 x total - 14.28 - 0.25 - 0.53 - 0.37 = 12.63. With hw0's "32 GiB" it comes out at about 13.6, not 12.63.
2. UNEXPLAINED: "14.28 GiB" against "14.14 GB" (what the difference is made of); "0.25 GiB of buffers outside PyTorch"; "0.53 GiB of activations measured on a trial step" (what a trial step is comes only in section 3); "0.37 GiB of CUDA graphs" (CUDA graphs are known from hw0, but not why they hold memory); the card's total memory.
3. EXPLAIN BACK: The cache room is what is left of the 90% of the card vLLM may use, after the weights (14.28 GiB) and vLLM's working memory (buffers, activations from a trial step, CUDA graphs). At 56 KiB per token, that is 236,544 tokens. This lesson is about that room.
4. QUESTIONS:
   - "14.28 GiB: the whole 7B as held in memory ... 14.14 GB is the part each step multiplies by": what is held but not multiplied? (Section 3's at-scale box hints at "the input table" for the 70B, but not for the 7B, and not here.)
   - "0.53 GiB of activations measured on a trial step": what decides the size of the trial step? Does it depend on my workload?
5. MISCONCEPTION: "The weights take 14.14 GB, so the room is just memory minus 14.14 GB."
6. FOLLOW: 3

## 1 Fragmentation: what does reserving room for each request cost?

1. LOST AT: main line, "Each would reserve its prompt plus 4,096 tokens, about 4,153 on average, and use 554 of them". 57 + 498 = 555, and the page has not yet said that the last token is never cached (section 3). Later in the same section, also main line: "The vLLM paper measured the same effect in three versions of Orca (OSDI 2022) as its authors reimplemented them". Why three versions? Whose authors reimplemented them, Orca's or vLLM's? Orca is known to me only as the source of the names "iteration-level scheduling" and "selective batching" (lesson 3).
2. UNEXPLAINED: "554" (against 555); "three versions of Orca ... as its authors reimplemented them"; "OSDI 2022" (a venue, harmless); the split of the 86.7% into reserved against internal (the definitions give three kinds, but the measurement gives one number).
3. EXPLAIN BACK: Fragmentation is memory set aside that holds nothing useful. In a KV cache it has three kinds: reserved (for answer tokens not written yet), internal (for tokens that never come), and external (gaps too small for anyone). A contiguous cache must reserve prompt plus max_tokens per request, because the answer length is unknown. On the 256 chat requests, only 13.3% of such reservations would hold keys and values, so only 56 requests would fit, where the desk, which does not reserve, ran 64 and stayed under 12.5% full. The vLLM paper found the same: 20.4% to 38.2% of memory used in reimplemented Orca.
4. QUESTIONS:
   - "Reserved: room held for answer tokens not written yet. Internal: room held for tokens that will never come": in the 86.7%, which part is reserved and which is internal? Is the difference only whether we look before or after the answer ends?
   - "The server does not know how long the answer will be, only the most it may be": could a server predict the length, or reserve in steps (say 512 at a time) and copy when it runs out? Why not do that instead of paging?
   - "The desk, which does not reserve, ran all 64 users at once": what stopped it at 64? The closed loop of 64 users, or the room? (I believe the loop, but the sentence makes it sound like a capacity result.)
5. MISCONCEPTION: "Fragmentation means gaps between requests (external)." In fact, almost all of the 86.7% is the reserved or internal kind. External fragmentation is only mentioned in the aside.
6. FOLLOW: 4

Asides: "Why is the reserved room so much larger" is clear and useful (the 1,024 and 2,048 limits). The check-yourself (400 / 2,148 = 18.6%) is correct and doable.

## Figure: Twelve chat requests, room reserved against room used

1. LOST AT: None. The toggle "Pages of 64 tokens (section 2)" shows a mechanism not yet taught, but it says so.
2. UNEXPLAINED: none beyond the forward reference.
3. EXPLAIN BACK: twelve real requests drawn to scale: long reserved bars, mostly empty, against short page-rounded bars.
4. QUESTIONS: none new.
5. MISCONCEPTION: none.
6. FOLLOW: 5

## 2 Paging: how does vLLM stop the waste?

1. LOST AT: main line, step list, "Both decode. A fills its third block and gets block 4; B fills its first and gets block 5." A's third block has 22 of 64 filled, so it needs 42 more tokens. B's has 40, so it needs 24. Both decode one token per step, so B fills first and should get block 4, not A. Next, "C grows past 128 tokens and gets block 0, one of A's ... (the block freed last is handed out first)". A's four blocks were freed "at once". Which of 0, 1, 2, 4 counts as "freed last"? I would have guessed 4. Only section 6's aside (vLLM frees "the request's last block first") hints that blocks are freed in reverse, and that is said of vLLM, not the toy.
2. UNEXPLAINED: "PagedAttention" (named, not distinguished from "paged KV cache"); "owned by Virtual memory" (pages and page tables of an operating system are named as the model but not explained; I treat them as unknown); "its 3,695 usable blocks, section 3" (forward); "9.17 blocks per request" against "9.2" (same number, rounded); "vLLM would hand out A's partly filled block 4 first and keep A's full blocks for later reuse (section 6)" (why a free block's being full matters is unknown here); the arrival pattern of the toy run (all 256 at once? how many users?), which explains why the slots' median first token is 23.6 s; "PyTorch 2.14"; "28 layers" (aside; the 7B's layer count was not in my summaries).
3. EXPLAIN BACK: Paging cuts the cache room into equal blocks of 64 tokens. A request gets one block at a time from anywhere, only when its last one is full, and keeps a block table listing its blocks in order. Position p lives in block table[p // 64] at offset p % 64, and the attention kernel reads through the table, so blocks need not be adjacent. The only waste is the unfilled rest of each last block (5.7% on the chat workload), and any free block serves anyone, so external fragmentation is gone too: about 403 chat requests would fit where reservations fit 56. On the toy, pages gave answers identical to slots when the batches were the same. In the same 192 MiB, pages ran 2.3 times as many requests, made 1.6 times the tokens and started the median request 27 times sooner. Answers changed in 205 of 256 cases because batches differed (lesson 2's batch invariance), not because of the cache.
4. QUESTIONS:
   - "The attention kernel reads each request's keys and values through its table, so the blocks need not be next to each other": does reading scattered 128 KiB pieces cost speed compared with one contiguous read? (The block-size aside says the cost of other sizes was not measured, but says nothing about paged against contiguous.)
   - "With the same memory, pages ran 2.3 times as many requests on average": is paging always better? Only the aside reveals that the paged toy preempted 488 times, and that with a quarter of the memory it did worse than the slots. The main line leaves me thinking pages win for free.
   - "By blocks, about 403 chat requests would fit": that counts every request at its final length. Since requests sit at different points of their answers, could more than 403 actually run at once?
5. MISCONCEPTION: "Paging makes more requests fit with no downside." The main line hides the cost: admitting on the prompt alone overcommits, so the cache runs out mid-answer and preemption follows. That lives only in the aside, and only by forward reference to section 4.
6. FOLLOW: 4

Asides: the code aside is readable for a PyTorch user (gather, advanced indexing, block 0 as padding hidden by the mask). The block-size aside gives a clear reason (waste at most one block, against table length and small reads), and 64 x 56 KiB = 3.5 MiB, 128 KiB per layer, checks out.

## Figure: Three requests in a pool of 24 blocks

1. LOST AT: the same as section 2 (B should need a block before A; why block 0 for C).
2. UNEXPLAINED: "free blocks are handed out by the toy's rule (the block freed last goes out first)": the order at the start (why 0, 1, 2, 3 ... in sequence) and the order in which A's blocks are freed.
3. EXPLAIN BACK: an illustration of blocks given on demand, tables that are not contiguous, and freed blocks reused by anyone.
4. QUESTIONS: "A's table now reads 0, 1, 2, 4": would it not be 0, 1, 2, 5 if B filled its block first?
5. MISCONCEPTION: none beyond the ordering puzzle.
6. FOLLOW: 4

## 3 KV cache capacity: how many requests fit?

1. LOST AT: main line, "the start-up log shows that step's activations growing from 0.53 to 1.04 GiB". That is 0.51 GiB more, but the room shrank by 0.65 GiB (12.63 to 11.98). Where did the other 0.14 GiB go? Also: "one fewer than lesson 1's 308". Lesson 1's summary has no 308 (it says only that 64 users at 4,096 tokens do not fit), so I must take it on trust.
2. UNEXPLAINED: the 0.14 GiB gap; "lesson 1's 308"; "null block ... block-table entries point to when they stand for no real block" (why a table would point at no real block is not said); "the 1.05-billion-parameter input table ... only looked up" (at-scale box: the embedding table is not named as such); "8 NVIDIA H200 GPUs": how one model's cache is spread over 8 GPUs is not explained (tensor parallelism is unknown to me); "fp8" (glossed, fine).
3. EXPLAIN BACK: Capacity is usable blocks divided by blocks per request. A request of n tokens needs n - 1 positions rounded up to blocks, because the last token is never fed back. Raising the cap to 512 shrinks the room to 3,504 blocks, because vLLM's trial step at start-up is sized by the cap. One block is held back (the null block), so 3,503 / 12 = 291 requests of 768 tokens fit. Measured: 291 ran untouched, and every larger wave preempted exactly N - 291. At the default cap the room would hold 307, but the cap of 256 binds first. On chat lengths the room holds about 403, and with lengths unknown the count changes step to step.
4. QUESTIONS:
   - "Memory, not compute, decides how many users fit": lesson 3 said a decode step is compute-bound past about 155 requests. So which decides the number of users I should run: memory, the compute roof, or the latency promise?
   - "the 1.05-billion-parameter input table ... a decode step reads 70.6 GB of them, because the table is only looked up": is this the same reason the 7B's 14.28 GiB and 14.14 GB differ?
   - "On one machine of 8 NVIDIA H200 GPUs ... the remaining memory holds about 6.4 million tokens": can a single request's cache sit across all 8 cards as one pool, or does each card have its own room?
5. MISCONCEPTION: "Raising max_num_seqs gives more room for requests." It gives less room (224,256 against 236,544) while allowing more requests, which is exactly what leads to preemption.
6. FOLLOW: 4

The check-yourself (2,499 positions, 40 blocks, 92 requests) is correct and well chosen.

## Figure: One wave of N requests of 768 tokens: how many are preempted?

1. LOST AT: None.
2. UNEXPLAINED: "medians of 3 repeats (every repeat gave the same count)" is fine.
3. EXPLAIN BACK: The measured preemption counts sit exactly on the line N - 291.
4. QUESTIONS: none new.
5. MISCONCEPTION: none.
6. FOLLOW: 5

## 4 Preemption: what happens when the room runs out?

1. LOST AT: main line, in the definition: "With prefix caching on, as on the desk (section 5), any of its full blocks that no one has taken meanwhile is found again by name and not recomputed." The previous sentence says vLLM "frees every block" of the request. How can a freed block still hold its keys and values? What is a block's "name"? Names are defined in section 5. That a free block keeps its contents and name until handed out again is said only in section 6's closed aside. The whole pause analysis ("Nobody takes a block in that time, so its 11 blocks still hold its keys and values: the prefill finds them by name") rests on this unexplained idea.
2. UNEXPLAINED: "found again by name" (forward reference to section 5); freed but still holding contents (section 6 aside); "All 292 requests move in step": with lesson 3's 2,048-token budget, 292 x 64 = 18,688 prompt tokens take about 10 steps to admit, so do they really move in step?; "29.1 ms (the wave's median time per token)"; "from 256 to 280 requests the time per token rose from 23.4 ms to 28.3 ms ... a rise that capacity cannot explain (its cause was not measured)"; in the asides, "FlashInfer", "the priority policy", "the bench's PCIe link ... 28.9 GB/s" (hw0's summary gives only the 13.2 GB/s all-reduce; the 28.9 is new to me but stated), and why the room's memory shrank from 11.98 to 11.21 GiB with fp8.
3. EXPLAIN BACK: When a running request needs a block and none is free, vLLM frees all the blocks of the request that started last and puts it at the front of the queue. When room returns, a prefill over its prompt and its tokens so far rebuilds whatever of its cache was taken, and blocks nobody took are found again and not recomputed. In the wave of 292, all requests need their 12th block in the same step: 291 free blocks serve the 291 oldest, and the newest waits about 63 tokens' time (1.8 s) for the others to finish, then writes its last 63 tokens alone. Its user sees the answer stop mid-sentence for seconds, and the wave makes fewer tokens per second (2.3% fewer at 292, 9.5% at 384). In a steady loop with the cap at 512, preemptions cost 17.5% of throughput and pauses up to 9.7 s. Nothing is lost: the request finishes later.
4. QUESTIONS:
   - "from 256 to 280 requests the time per token rose from 23.4 ms to 28.3 ms with nothing preempted, a rise that capacity cannot explain": is this not lesson 3's compute roof (past about 155 requests a decode step is compute-bound, so the step grows with B)? If so, why "not measured"? If not, why not?
   - "So this pause is the wait for room, not the recomputing": then would it be better to refuse to admit the 292nd request (it would wait at the start instead of mid-answer)? Why does vLLM admit requests whose future blocks it cannot guarantee?
   - "vLLM frees every block of the request that started last": why all of its blocks, and not just enough of them, or blocks of several requests?
5. MISCONCEPTION: "Preemption is slow because the cache must be recomputed." The page argues the opposite (the pause is waiting for room), but a reader who skims takes "preemption (by recompute)" literally. A second one: "preempting the newest is fairest." The page gives the reason only in the aside.
6. FOLLOW: 3

Asides: the swap aside is a strong argument (1.5 ms each way against 2 s pauses, and swapping would not shorten the wait). The fp8 aside is clear, and its cautions (kernel changed, quality not measured) are honest.

## Figure: Token arrivals of 12 answers in a wave of 320

1. LOST AT: None.
2. UNEXPLAINED: "(29 preempted, by section 3's rule)" is fine.
3. EXPLAIN BACK: The preempted answers show a long gap in their ticks. The others tick steadily.
4. QUESTIONS: Do the preempted answers resume at the same speed as before, or faster, since fewer requests are running then?
5. MISCONCEPTION: none.
6. FOLLOW: 5

## 5 Prefix caching: can requests share a cache?

1. LOST AT: None in the main line. The nearest stop: "a block matches only if every token before it matches too, which is exactly when its keys and values are the same: a key depends on every earlier token of the request." I know from the transformer page that layers mix earlier tokens through attention, so I can reconstruct the reason, but the page does not give it.
2. UNEXPLAINED: "SHA-256" (named, harmless); "radix tree" (glossed in the aside); "SGLang, the course's other engine" (forward reference, lesson 7); "KV cache on disk" (DeepSeek box: a tier below GPU memory, first hinted here and explained only in section 6's aside); the position question: does the chain also guarantee the same positions? (It does implicitly, but this is not said.)
3. EXPLAIN BACK: A full block is named by a hash of the previous block's name and its own 64 token ids, and it is kept after its request ends. A later request whose prompt starts with the same tokens points its table at those blocks and computes only the rest. On the shared prompt workload, the 2,048-token system prompt's 32 blocks are found, about 36 tokens are computed instead of about 2,084, and the first token comes 9.17 times sooner at 1 user. At 16 users it is 8.62 times sooner with 5.67 times the requests per second, partly because long prefills no longer slow everyone's decode steps. The shared blocks are held once, however many requests use them. So put shared text first: one changed token early changes every later block's name.
4. QUESTIONS:
   - "Adding today's date after the first word of the system prompt changes the first block's name, then every later name in the chain": if the same 64 tokens appear later in a different prompt, at a different position, can they ever be reused? Why not?
   - "keep it in memory after its request ends": does this ever hurt? Does keeping finished caches take room from running requests, or are they given up the moment someone needs a block? (Section 6 answers this, in part only in its aside.)
   - "even by requests running at the same time": if two requests share a block and one of them is preempted, is the shared block freed?
5. MISCONCEPTION: "Any repeated text anywhere in the prompt is cached." Only a common start, in whole blocks, matches.
6. FOLLOW: 4

Asides: the hit-rate aside checks out (19/20 x 98.3 = 93.4; 127/128 x 98.3 = 97.5). Its title says "98% at 16", but the measured figure is 97.53%, a small rounding mismatch.

## Figure: Two questions, one system prompt: the block names

1. LOST AT: None.
2. UNEXPLAINED: "first 8 hex digits" (hex is assumed known; fine for an engineer).
3. EXPLAIN BACK: With the same system prompt, all names match. With a date added to its first line, every name differs.
4. QUESTIONS: none new.
5. MISCONCEPTION: none.
6. FOLLOW: 5

## 6 Eviction: how long does a cached prefix stay?

1. LOST AT: main line, "vLLM hands out the named free block that was freed longest ago first (least recently used, LRU)". Section 2 said the toy hands out the block freed last first, and that vLLM "would hand out A's partly filled block 4 first". Here, the named block freed longest ago goes first. Which free block goes first, and when, is explained only in the closed aside (unnamed blocks to the front, named ones to the back). Without that aside the main line and section 2 seem to contradict each other. Also "C found none": the prefix's 32 blocks were freed together, so why are they not evicted one by one, leaving a partial hit at some filler size?
2. UNEXPLAINED: "cache-use gauge" (what vLLM reports, and where); "the filler never ran all its requests at once" (why is given only as "likely ... calculated and not measured"); "freed longest ago" against "last used" (for a block reused by a hit, which counts?); in the asides, "os.memfd_create", "--kv-offloading-size"; the figure's "medians of 2 repeats" against the sources' "3 and 2 repeats".
3. EXPLAIN BACK: When a block must be given out, a cached block's name is erased and its memory reused (eviction). vLLM reuses the named free block freed longest ago, so a cached prefix lives until about one room's worth of new blocks has been handed out after its last use. Measured: the system prompt survived fillers handing out up to 3,712 blocks and was gone after 3,840, against 3,695 usable. Meanwhile the cache-use gauge never passed 57%, because it counts finished requests' cached blocks as free, which they are. So how full the cache looks says nothing about how long a prefix lasts; the blocks handed out since its last use do.
4. QUESTIONS:
   - "its blocks that have a name (full blocks) go to the back ... the request's last block first" (aside): why last block first? Is it so that a prompt's early blocks, the most shareable, are evicted last?
   - "a cached prefix lives until enough new blocks have been handed out after its last use": with a busy service at hundreds of tokens per second, how many seconds is one room? Is a system prompt shared by every user effectively never evicted?
   - "C found none and took 141 to 142 ms": between 3,712 and 3,840 blocks, would C have found part of the prefix (some early blocks)? Is a partial hit possible with a hash chain?
5. MISCONCEPTION: "A cache at 57% full has room to keep my prefix." The section corrects this explicitly, which is good. The remaining one: "LRU means the block freed last goes first" (the toy's rule in section 2 is the opposite of LRU, and both are called "the rule").
6. FOLLOW: 3

Asides: the free-queue aside is the most important paragraph of sections 4 to 6, and it is closed. The offloading aside is clear (4 ms against 126 ms).

## Figure: Question C after a filler of N requests

1. LOST AT: None.
2. UNEXPLAINED: "medians of 2 repeats" against the text's "3 and 2 repeats".
3. EXPLAIN BACK: C's first token is about 15 ms until the filler reaches about one room of blocks, then about 141 ms.
4. QUESTIONS: Where exactly between 232 and 240 requests does it switch?
5. MISCONCEPTION: none.
6. FOLLOW: 5

## Summary for later, and What is still open

1. LOST AT: None. Everything restates the sections.
2. UNEXPLAINED: "Held-back block: One block vLLM never hands out" (why it exists is still unclear); "offloading" (taught only in an aside, yet listed in the terms table).
3. EXPLAIN BACK: Reserving wastes most of the room. Blocks of 64 given on demand waste only part of a last block. Capacity is usable blocks over blocks per request (291 measured exactly). Past capacity, vLLM preempts the newest request, whose user waits seconds mid-answer. Full blocks named by a hash chain let shared prompt starts be stored once and reused (9.17 times sooner first token). Cached blocks are evicted LRU, after about one room's worth of new blocks.
4. QUESTIONS:
   - "Memory, not compute, decides how many users fit": against lesson 3's compute roof at about 155 requests, which wins in practice on the desk?
   - "a queue forms long before the GPU is full": how, if capacity is 291?
5. MISCONCEPTION: none new.
6. FOLLOW: 5

## The three places most likely to make a newcomer give up

1. Section 4's definition and pause analysis. They rely on freed blocks keeping their contents and being "found again by name". Names are defined only in section 5, and the free queue that keeps freed blocks intact is explained only in section 6's closed aside. The arithmetic (292 x 11, 63 x 29.1 ms, 0.61 s) is correct, but the reader cannot see why the 11 blocks are still intact.
2. Section 2's step list. B needs a new block before A (24 tokens to go against 42), yet A gets block 4, and C gets block 0 under a "freed last goes first" rule whose order is never shown. The section 2 line "vLLM would hand out A's partly filled block 4 first" then reads as contradicting section 6's "named block freed longest ago first". Together these make the allocation rules feel arbitrary.
3. The memory accounting at the start (the desk card and section 3). 14.28 GiB against 14.14 GB is "reconciled" in a lesson 1 I do not have. The card's total memory is not given, so 12.63 cannot be checked. The room shrinks by 0.65 GiB when activations grow by 0.51 GiB. Each is small, but together they make the lesson's central number, the room, feel unverifiable.

## The single change that would help most

Put the free queue in the main line, once, before section 4, for example as a short paragraph at the end of section 2 or the start of section 4. When a request ends or is preempted, its blocks go back to a free queue but keep their contents. Full blocks also keep a name (section 5) and go to the back. A partly filled last block goes to the front and is reused at once. A newcomer takes blocks from the front. Sections 4 (found again by name), 5 (kept after the request ends) and 6 (LRU, the gauge that counts cached blocks as free) all depend on this. It would also resolve the section 2 / section 6 ordering contradiction: say there that the toy uses last-freed-first and vLLM uses this queue. While there, fix the step list so B gets block 4 (or give B the longer remainder).
