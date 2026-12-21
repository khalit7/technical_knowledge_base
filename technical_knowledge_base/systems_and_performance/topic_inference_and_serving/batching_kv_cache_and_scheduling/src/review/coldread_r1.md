# Cold read, lesson 4 (text_v1): paged KV cache, capacity, preemption, prefix caching, eviction

Reader: an ML engineer who knows PyTorch, training and the transformer, plus only what the summaries hw0, inf0, inf1, inf2 and inf3 say.

## Where we are (intro, puzzle, setup, You need)

1. LOST AT: None in a blocking sense. The first wobble, in the main line: "which it hands out in blocks of 64 tokens' room each (lesson 1 named them; section 2 is about them)". The inf1 summary never mentions blocks, so "lesson 1 named them" points at something I do not have. The forward pointer to section 2 saves it.
2. UNEXPLAINED:
   - "its working memory" (vLLM's): what it holds (activations? the recorded steps?) and how big it is.
   - "lesson 1 named them" (blocks): not in my lesson 1 summary.
   - "(which shrinks the room to 224,256 tokens)": no reason given; section 3 later says it "was not measured".
   - "filled at most 12.5% of the room": 64 users × 554 tokens is about 35,500 tokens, which is 15% of 236,544. Why the maximum is below that is not said (presumably because the requests are at different points in their answers).
   - "FlashAttention 2 (the attention kernel vLLM picks on this card)": named but not explained; "kernel" is known from hw0, so this is acceptable.
   - "the shared prompt workload ... medians of 3 repeats": fine.
3. EXPLAIN BACK: The desk is the 7B in bf16 served by vLLM on one RTX 5090. Every token leaves a key and a value in every layer, 56 KiB per token. vLLM sets aside 12.63 GiB as cache room, 236,544 tokens, handed out in blocks of 64 tokens. The lesson asks three questions: why reserving room for the longest answer would fit only 56 chat requests when the desk ran 64 using at most 12.5% of the room; why exactly 291 requests of 768 tokens fit at a cap of 512 and the 292nd forces a preemption; and why a shared 2,048-token system prompt makes the first token 9.17 times sooner.
4. QUESTIONS:
   - "With the cap lifted to 512 (which shrinks the room to 224,256 tokens)": why would allowing more requests per step take memory away from the cache?
   - "yet the desk ran 64 at once and filled at most 12.5% of the room": if 87% of the room sat empty, why not run many more users? (Is the batch cap of 256 the limit, or the compute roof from lesson 3?)
   - "because vLLM kept that prompt's cache from an earlier request": is it safe to share one user's cache with another user?
5. MISCONCEPTION: that the cache room is a fixed share of what the model needs, rather than whatever memory is left after the weights and vLLM's working memory, which changes with settings like the batch cap.
6. FOLLOW: 4

## The desk (figure)

1. LOST AT: "12.63 GiB after the weights (14.28 GiB)". Every earlier summary says the weights are 14.14 GB. I have to stop and ask whether 14.28 GiB is the same thing: it is a different unit and a different number, and 14.14 GB is about 13.2 GiB. Presumably 14.28 GiB is all the weights, embeddings included, against 14.14 GB of multiplied weights, but nothing says so. Main line (figure caption).
2. UNEXPLAINED: "14.28 GiB" against 14.14 GB; "vLLM's working memory"; "that last line of the card" (the figure's lines are not described in the text, so I cannot tell which line is meant).
3. EXPLAIN BACK: The figure shows the desk: the 7B on GPU 0, served by vLLM. With 90% of memory allowed, the weights take 14.28 GiB, vLLM keeps some working memory, and 12.63 GiB is left for the cache, 236,544 tokens at 56 KiB each. The lesson is about that cache room.
4. QUESTIONS:
   - "12.63 GiB after the weights (14.28 GiB) and vLLM's working memory": how much is the working memory, and what decides its size? (From 32 GiB × 0.9 I get about 1.9 GiB, but I had to compute that myself.)
   - Is 14.28 GiB the same weights as lesson 0's 14.14 GB?
5. MISCONCEPTION: that the weights are a different size here than in lessons 0 to 3.
6. FOLLOW: 4

## 1 Fragmentation: what does reserving room for each request cost?

1. LOST AT: "The rule explains all of it: the waste is the reserved answer room the answers never used". "The rule" reads as a reference to a rule stated earlier, and none was. I reread the section looking for it before realising the sentence itself is the rule. Main line. A smaller stop: "only 20.4% to 38.2% of their KV cache memory held real token states". "Token states" is new wording for keys and values.
2. UNEXPLAINED:
   - "FasterTransformer" (Orca I know from lesson 3).
   - "real token states".
   - "The desk, which does not reserve": how it avoids reserving is deferred to section 2 (fine as a forward reference).
   - The difference between "Reserved" and "Internal" is clear on paper, but how a server can tell them apart while a request runs is not said (it cannot; only the end decides).
3. EXPLAIN BACK: Fragmentation is memory set aside that holds nothing useful. It comes in three kinds: reserved (room for answer tokens not written yet), internal (room for tokens that never come because the answer ended early) and external (free gaps too small for the next request). A simple contiguous cache must reserve prompt plus max_tokens for each request, because it cannot know the answer's length. On the chat workload that is about 4,153 tokens reserved per request against 554 used: 13.3% useful, 86.7% wasted, so only 56 requests would fit where the desk ran 64. The vLLM paper found 20.4% to 38.2% useful in 2023's systems.
4. QUESTIONS:
   - "so it reserves prompt plus that maximum when the request starts": why not reserve a little and grow the piece when it fills, the way a Python list or std::vector doubles its buffer? Is the copying the problem, or the gaps it leaves?
   - "its cache never passed 12.5% full": with 64 users averaging 554 tokens I get about 15%. Is 12.5% lower because the requests are at different stages of their answers at any moment?
   - "only 20.4% to 38.2% of their KV cache memory held real token states": those systems were serious production engines; why did they reserve at all? Was nobody aware of the cost?
5. MISCONCEPTION: that "fragmentation" here means the same as in an OS textbook, external gaps mostly. In this lesson almost all of the waste is reserved and internal room, and the aside notes that external gaps only "add to this".
6. FOLLOW: 4

## 2 Paging: how does vLLM stop the waste?

1. LOST AT: In the main line, the code block: "blk = self.tables.gather(1, (p // self.bs)[:, None])[:, 0]". `self.bs` is never explained. A PyTorch user reads `bs` as batch size, which makes `p // self.bs` nonsense until they guess that it is the block size. The tensor shapes are not given either (what the `:` in `self.k[i][blk, :, p % self.bs]` stands for), and neither is what fills the table rows of requests that hold fewer than `nb` blocks. Next, also in the main line: "205 of the 256 answers differed from the slots' answers token for token". A newcomer stops here, because a cache that is "exact" changing most answers is alarming. The page gives the cause as different batches and recomputation, but it does not connect this to lesson 2's batch invariance, which is exactly that effect.
2. UNEXPLAINED:
   - "self.bs", "self.lens" (only a comment), "nb" is explained, the shape of "self.k[i]" (blocks × heads × 64 × head size?), "kk = self.k[i][self.tables[:, :nb]]" for requests with shorter tables (padding entries? masked?), and "..." (the elided lines that do the laying end to end).
   - "pages and page tables, owned by Virtual memory": the OS analogy is not explained, and the page reference is not in my background.
   - "about 403 chat requests would fit": 3,695 / 9.2 gives 401. The 403 presumably comes from the unrounded mean, but "usable blocks" is not introduced until section 3.
   - "Preemptions 488 (139 requests)": preemption is only sketched in the intro; the table needs section 4.
   - "what in the bf16 arithmetic changes them was not measured".
3. EXPLAIN BACK: Paging cuts the cache room into equal blocks of 64 tokens and gives a request a new block, from anywhere, only when its last block is full. Each request keeps a block table listing its blocks in order, and position p lives in block table[p // 64] at offset p % 64. The only waste is the empty part of each request's last block: 5.7% on the chat workload, so about 403 chat requests would fit instead of 56. Equal blocks also remove external gaps. On the toy, the same 192 MiB ran 2.3 times as many requests and gave 1.6 times the tokens per second, and answers were identical to the slots' answers when the batches were the same.
4. QUESTIONS:
   - "By blocks, about 403 chat requests would fit in the desk's room at once": so can the desk serve 403 chat users? Lesson 3's batch cap of 256 and its compute roof would seem to stop it first; which limit wins now?
   - "The toy admits a request whenever its prompt fits, so its requests often outgrow the blocks": does vLLM admit the same way? If so, why does it not preempt this much? If not, what rule does it use?
   - "The copy into a contiguous tensor keeps the toy simple; vLLM's kernel reads the blocks where they are": does reading scattered blocks make attention slower than reading one contiguous piece, and by how much?
   - "C grows past 128 tokens and gets block 0, one of A's": blocks 8 to 23 were still free. Why does C get block 0 and not block 8? (Section 6 later says freed blocks go to the back of the queue, which would give block 8.)
5. MISCONCEPTION: that paging changes the model's answers (205 of 256 differed). The control shows the cache is exact; the different batches are what change the answers. A second one: that `bs` in the code is the batch size.
6. FOLLOW: 3

## 3 KV cache capacity: how many requests fit?

1. LOST AT: In the main line: "a request of n tokens (prompt plus answer) needs n − 1 positions ... (the last token's key and value are never written: no later token reads them)". The reason given is a little off for a newcomer. I would expect the last token's key and value to be computed and written like every other token's. What actually happens is that the last answer token is sampled and never fed back through the model, so its key and value are never computed. As worded, I have to guess whether vLLM computes them and then skips the write. Smaller, also in the main line: "vLLM keeps one block back (a placeholder it never hands out)". A placeholder for what is not said.
2. UNEXPLAINED:
   - "a placeholder it never hands out" (its purpose).
   - "why vLLM keeps 0.65 GiB more for itself at the larger cap was not measured".
   - "one fewer than lesson 1's 308": 308 is not in my lesson 1 summary (it says only that 64 users at 4,096 tokens do not fit).
   - In AT SCALE: "128" (the head size, unlabelled in "2 × 80 layers × 8 KV heads × 128 × 1 byte"); "8 NVIDIA H200 GPUs ... the remaining memory holds about 6.5 million tokens", which treats 8 cards' memory as one pool without saying how the model and cache are split across cards.
3. EXPLAIN BACK: KV cache capacity is the number of requests whose caches fit at once: usable blocks (all blocks minus one held back) divided by the blocks each request needs, where a request of n tokens needs n − 1 positions rounded up to whole blocks. A 768-token request needs 12 blocks. At a cap of 512 the room is 3,504 blocks, so the rule predicts 3,503 / 12 = 291. The measured waves matched exactly: 291 ran untouched and every wave of N preempted N − 291. Capacity depends on request lengths, not model speed: about 403 for the chat workload. Because answers grow, the number that fits changes from step to step.
4. QUESTIONS:
   - "vLLM keeps one block back (a placeholder it never hands out)": why does vLLM need a block it never uses?
   - "about 790 users at 8,192 tokens each": on 8 GPUs, is the cache split across the cards (each holding some layers or some heads)? Does one request's cache live on one card or on all 8? Does the division still hold?
   - "Memory, not compute, decides how many users fit": lesson 3 said that past about 155 requests a step becomes compute-bound. At 291 requests, is memory the only limit, or are users just getting slower tokens too?
5. MISCONCEPTION: that the rule applies to a mixed workload as a single division. With answers of unknown length, the count that fits is a moving quantity, not one number; the formula is only exact for identical requests whose length is known.
6. FOLLOW: 4

## 4 Preemption: what happens when the room runs out?

1. LOST AT: In the main line: "291 requests made 9,671 tokens per second". Lesson 3 told me the desk tops out at about 4,128 tokens per second at 256 users, limited by compute. 9,671 is more than twice that, and nothing explains the gap. (I can guess that the 64-token prompts here cost much less arithmetic than lesson 3's 512-token prompts, which were 65% of the work, but the page does not say so.) The next stop: "from 256 to 280 requests the time per token rose from 23.4 ms to 28.3 ms with no preemption at all, a step the rule above does not explain". Which rule? The capacity rule never predicted times. Lesson 3's compute roof would predict some rise (about 10% from 256 to 280), but not 21%; the page should say which rule it means.
2. UNEXPLAINED:
   - "paused for 1.8 s": what the request waits for during the pause (blocks freed by finishing requests? its turn in the queue?).
   - "the wave ends only when its preempted request has caught up, 0.57 s after the others": why only 0.57 s when the pause was 1.8 s? (I can work it out: it was preempted late, near its 12th block, and waited for the others to finish. The page does not say this.)
   - "up to 372 requests at once" against a capacity of 291 for 768-token requests (prompt 512 + answer 256 is 768 tokens).
   - In the aside: "_preempt_request", "the priority policy", "FlashInfer", and "the room's memory also shrank from 11.98 to 11.21 GiB" (why it shrank).
3. EXPLAIN BACK: When a running request needs a new block and none is free, vLLM takes every block from the request that started last, puts it at the front of the waiting queue, and later rebuilds its cache with one prefill over its prompt and the tokens it had written. Nothing is lost, but that user's answer stops mid-sentence for seconds: 1.8 s at 292 requests, a median of 6.2 s at 384. The whole wave makes fewer tokens per second (9.5% fewer at 384), and lesson 3's closed loop with the cap at 512 lost 17% to 187 preemptions. Past capacity, a bigger batch gives preemptions, not throughput.
4. QUESTIONS:
   - "about 1.5 ms each way (calculated), cheap next to the 2 s pauses measured here. vLLM 0.35 has no swap mode, only recompute": if swapping costs 1.5 ms and the pause is 2 s, why did vLLM drop swapping? Would swapping even shorten the pause, or is the pause mostly waiting for room, which swapping would not change?
   - "Lesson 3's closed loop ... ran up to 372 requests at once": how can 372 run when only 291 requests of that length fit? Is it because they are at different stages and hold fewer blocks, and vLLM admits on the prompt alone, betting that some finish?
   - "the newest has usually written the fewest tokens to redo": is first-come-first-served fair here? The newest user has already waited, and then waits again mid-answer.
5. MISCONCEPTION: that the pause is the time to recompute the cache, so a faster recompute or swapping would remove it. The swap aside invites this by comparing 1.5 ms with a 2 s pause. The pause is most likely the wait for blocks to come free; the page says only that its parts "were not measured separately".
6. FOLLOW: 3

## 5 Prefix caching: can requests share a cache?

1. LOST AT: None blocking. The first unclear point is in the main line: "when a request ends, keep its full blocks in memory". A few lines later: "The cache also saves memory: the 32 shared blocks are held once, however many requests point at them". The hit-rate aside then says that at 16 users only the first of 128 requests misses. Both imply that running requests share blocks, not only finished ones. If blocks were kept only when a request ends, the first 16 concurrent users would all miss. I am left unsure when a block becomes shareable.
2. UNEXPLAINED:
   - "named by its content" (resolved two paragraphs later by the hash chain; fine).
   - "first 2,057 tokens are the same" against the "2,048-token system prompt": the 9 extra tokens are presumably the template's markers, and this is only clear later ("the 9 shared tokens after the last full block"). It is also easy to confuse "the first 32 blocks (2,048 tokens)" with the 2,048-token system prompt itself; they are not the same tokens.
   - "SHA-256" (a name; fine).
   - "a radix tree" (explained in a clause).
   - In AT SCALE: "its KV cache on disk".
3. EXPLAIN BACK: Prefix caching keeps full blocks, each named by a hash of the previous block's name and its own 64 token ids. A later prompt that starts with the same tokens points its block table at those blocks and computes only the rest. On the shared prompt workload this turned a prefill of about 2,084 tokens into about 36: the first token came in 15.5 ms instead of 142 ms, and at 16 users requests per second rose 5.67 times, because long prefills no longer slowed everyone's decode steps. Because names chain, a block matches only if everything before it matches, so the shared part must come first; one changed word early breaks every block. Only full blocks are named, and the prompt's last token is always computed.
4. QUESTIONS:
   - "when a request ends, keep its full blocks in memory": can a block be shared while the request that wrote it is still running, for example two users sending the same system prompt at the same moment?
   - "56.3% of all input tokens ... were served from its KV cache on disk instead of being computed": how can reading from disk be faster than recomputing on a GPU? How big is that cache?
   - "a later request whose prompt begins with the same tokens points its block table at those blocks": is it safe to share one user's cached blocks with another user? Could timing reveal what someone else's prompt began with?
5. MISCONCEPTION: that any repeated text in a prompt is cached. Only a repeated start counts, block-aligned and from the very first token; the same paragraph later in a prompt, or after a date, hits nothing.
6. FOLLOW: 4

## 6 Eviction: how long does a cached prefix stay?

1. LOST AT: In the main line: "vLLM's KV cache use ... peaked at 57% during every filler of 224 requests or more: the filler never ran all its requests at once." The page states this without a reason. 224 × 16 = 3,584 blocks would fit, and 256 users were sending, so why did they never all run? (I guess each answer of 64 tokens ends before the next prompts are read, because of lesson 3's token budget, but that is my guess.) Before that, the free-queue rules (named blocks to the back, unnamed to the front, the front taken first) need a second read to see why "the block freed longest ago is evicted first".
2. UNEXPLAINED:
   - "from 256 users" (how 128 to 256 filler requests relate to 256 users).
   - "the exact block at which the prefix went was not pinned down".
   - "probably because each filler request's unnamed last block went straight back to the front": plausible, but stated as a guess.
   - In the aside: "--kv-offloading-size", "os.memfd_create".
   - The section 2 stepper is inconsistent with this queue: C received block 0, which A had freed most recently, while blocks 8 to 23 had been free longer.
3. EXPLAIN BACK: Eviction is erasing a cached block's name so its memory can go to another request. vLLM keeps free blocks in a queue: a finished request's named blocks go to the back with their contents, unnamed blocks go to the front, and new blocks are taken from the front. So the block freed longest ago goes first (LRU), and a block in use by a prefix hit leaves the queue. Measured: a cached system prompt survived fillers handing out up to 3,712 blocks and was gone after 3,840, about one room's worth. The cache-use gauge never showed more than 57%, because cached blocks of finished requests count as free; a prefix's life is measured in blocks handed out since its last use, not in how full the cache looks.
4. QUESTIONS:
   - "C grows past 128 tokens and gets block 0, one of A's" (section 2) against "a block freed by a finished request goes to the back": which is right for vLLM? Was the stepper simplified?
   - "the filler never ran all its requests at once": why not, with room for all of them?
   - "Larger and slower tiers ... let a service keep prefixes for hours": with a busy service turning over one room of blocks in seconds, should a team that relies on a shared system prompt expect it to stay cached on the GPU at all? Does sending it often keep it alive?
5. MISCONCEPTION: that a cache-use gauge below 100% means cached prefixes are safe. The lesson shows a prefix lost at a gauge of 57%; the free blocks it counts include cached ones.
6. FOLLOW: 3

## Summary for later

1. LOST AT: None.
2. UNEXPLAINED: "requests that fit = ⌊usable blocks ÷ blocks per request⌋" holds only for identical requests, and the formula does not say so. The terms table says "Block (page): 64 token positions of one request's cache", but section 5 has blocks shared by many requests.
3. EXPLAIN BACK: Reserving room per request wastes most of the cache. Pages of 64 tokens, handed out as tokens are written and found through block tables, waste only part of a last block. Capacity is usable blocks over blocks per request (291 of 768 tokens at the cap of 512, as measured). Past capacity vLLM preempts the newest request and recomputes it, costing its user seconds and the wave throughput. Full blocks named by a hash chain let shared prompt starts be reused, and they last about one room of newly handed-out blocks, LRU.
4. QUESTIONS:
   - "a queue forms long before the GPU is full": does this lesson's capacity limit or the batch cap make that queue? That question is left to lesson 5.
   - "the scheduler's policies and chunked prefill (lesson 5 will own them)": does chunked prefill change how many blocks a request holds when it is admitted?
5. MISCONCEPTION: that capacity is a single fixed number per card.
6. FOLLOW: 5

## The three places most likely to make a newcomer give up

1. Section 2's code block and the toy results right after it. The code has an unexplained `self.bs` (read as batch size), unstated tensor shapes, elided lines, and short tables with no stated padding. The results then say that 205 of 256 answers changed. Both arrive before the reader has settled the idea of a block table.
2. Section 4's numbers. 9,671 tokens per second for 291 requests contradicts lesson 3's ceiling of about 4,128 with no word on why (the prompts are short here). "A step the rule above does not explain" names no rule. The swap aside compares 1.5 ms of copying with 2 s pauses without saying what the pause is made of, so the reader cannot tell why vLLM recomputes.
3. Section 6's free queue. The mechanics (named blocks to the back, unnamed to the front, take from the front) contradict section 2's stepper, where C reuses A's block 0. The 57% gauge peak is unexplained, so "the gauge does not show it" feels like a puzzle on top of a puzzle.

## The single change that would help most

In section 4, say what a preempted request's pause is made of, worked through the wave of 292. Every request needs its 12th block at about position 704; the newest is evicted there; it waits about 1.8 s for the other 291 to finish their last ~63 tokens and free their blocks; then one prefill of about 768 tokens rebuilds it and it writes its last ~63 tokens, ending 0.57 s after the rest. Add one sentence saying why the waves run at 9,671 tokens per second against lesson 3's 4,128 (64-token prompts instead of 512). This turns the section's numbers from facts into consequences. It also shows that the 2 s pause is a wait for room, not recompute time, so swapping would not remove it, which answers the swap aside's open question.
