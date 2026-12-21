# Cold read, lesson 4 (text_v5): a newcomer's report

Reader: an ML engineer who knows the summaries of hw0, inf0, inf1, inf2 and inf3, and nothing else about serving.

---

## Where we are (with the lesson's question, setup and goals)

**1. LOST AT.** None that stops me. The nearest snag is in the main line: "(2) With the cap lifted to 512 (a larger cap keeps more memory for activations and buffers, so the room shrinks to 224,256 tokens)". I can accept that a larger cap shrinks the room, but not why it needs more activation memory; the reason is only in the desk card's closed aside.

**2. UNEXPLAINED.**
- "its working memory" ("the memory left after the weights and its working memory"): what is in it is not said until the closed aside.
- "blocks of 64 tokens' room each (lesson 1 mentioned them in passing...)": blocks are not in my lesson 1 summary. The page defers them to section 2, which is fine.
- "FlashAttention 2 (the attention kernel vLLM picks on this card)": named, and the parenthesis is enough.
- "a larger cap keeps more memory for activations and buffers": the reason is deferred to an aside.
- "oasst1", "OpenAssistant dataset": names only, and nothing depends on them.

**3. EXPLAIN BACK.** The desk is the 7B in bf16 on one RTX 5090 under vLLM, with 12.63 GiB (236,544 tokens) set aside for KV caches in blocks of 64 tokens. Three measurements frame the lesson. First, reserving prompt plus 4,096 tokens per chat request would fit only 56 requests, yet the desk ran 64 and used at most 12.5% of the room. Second, at a cap of 512, 291 requests of 768 tokens fit and the 292nd is preempted. Third, a shared 2,048-token system prompt makes later first tokens 9.17 times faster because its cache was kept. The lesson asks where caches live, why reserving wastes room, how many fit, and what happens when they do not.

**4. QUESTIONS.**
- "yet the desk ran 64 at once and filled at most 12.5% of the room": if vLLM does not reserve, what guarantees a running request will have room to finish? (Answered in sections 3 and 4: nothing does, so it preempts. A short warning here would help.)
- "left unset, vLLM 0.35 would size the cache from all the memory still free after start-up": is 0.9 then a smaller or a larger setting than the default, and why choose it?
- "the 292nd forces vLLM to preempt one": why one, and not the 292nd itself waiting in the queue?

**5. MISCONCEPTION.** That the 56 in measurement (1) was measured on a reserving server. The setup does not say it was computed; section 1 does say so later.

**6. FOLLOW.** 4

---

## The desk card (and its closed aside "Where the 12.63 GiB comes from")

**1. LOST AT.** Main line: none. Aside: "30.71 − 15.67 GiB free − 0.05 GiB already committed to the cache = 14.99 GiB". Why is cache memory already committed before the cache has been sized? Also "vLLM maps each of the 28 layers' cache in pieces of 2 MiB": why 2 MiB pieces? The number 28 for the layers appears here for the first time, though I can recover it from 56 KiB = 28 × 2 × 4 × 128 × 2.

**2. UNEXPLAINED.** (All in the aside.)
- "measure_kv_cache_bytes, in v1/worker/extensible_kv_cache.py": a code reference, harmless.
- "0.05 GiB already committed to the cache".
- "pieces of 2 MiB" and the reason for them.
- "the 1.09 GB input table, which a step only looks up": I take it to be the embedding table, but the page never says "embedding".
- "the warm-up step it measures them on samples a token for as many requests as the cap allows": readable, though "samples" could mean the sampler or "takes a sample of".

**3. EXPLAIN BACK.** The weights take 14.28 GiB. vLLM's start-up log reports 12.63 GiB for the cache: 236,544 tokens, 3,696 blocks of 64. The aside derives this as the 90% budget, minus what vLLM measured it uses for weights, buffers and graphs, minus room for the largest step's activations, rounded down to whole 2 MiB pieces per layer. At a cap of 512 the activation reserve grows, so the room drops to 3,504 blocks.

**4. QUESTIONS.**
- "vLLM maps each of the 28 layers' cache in pieces of 2 MiB": is this a GPU memory-mapping granularity, and would a different block size lose more or less to it?
- "It keeps 0.57 GiB free for the activations of its largest step": does the token budget of 2,048 set that largest step, or does the cap?
- "Lessons 0 to 3's 14.14 GB leaves out the 1.09 GB input table": so is the 8.40 ms floor still right? (Yes, if the table is only looked up, but the page could say so in a word.)

**5. MISCONCEPTION.** That the 14.28 GiB of weights and the 14.14 GB read per step disagree, which would make one of them an error. They are different quantities in different units, and the aside reconciles them.

**6. FOLLOW.** 4 (main line). The aside is a 3: dense, but optional.

---

## 1. Fragmentation: what does reserving room for each request cost?

**1. LOST AT.** None in the main line. The closest is "The vLLM paper's authors reimplemented Orca (OSDI 2022) with three rules ... only 20.4% to 38.2% of their KV cache memory held keys and values". With the third rule ("its exact length, known in advance") I would expect nearly 100%. The page does not say that the rest is room reserved for answer tokens not yet written (reserved fragmentation) plus gaps (external), although its own definitions would let it.

**2. UNEXPLAINED.**
- "because growing it later means copying it": why copying is unacceptable (cost? having to find a bigger free piece?) is implied, not said.
- "Then attention reads a request's keys as one array": why attention needs one array, and whether a kernel could read scattered memory. Section 2 answers this.
- "Orca (OSDI 2022)": known from inf3 only as the source of names. "OSDI" is not explained, and does not need to be.
- "Contiguous: reserve prompt + 4,096 / Pages of 64 tokens (section 2)" (figure toggle): it shows pages before they are defined, but it points forward.

**3. EXPLAIN BACK.** Fragmentation is memory set aside that holds nothing useful: reserved (for answer tokens not yet written), internal (for tokens that never come) and external (gaps too small for a newcomer). A contiguous cache must reserve prompt plus max_tokens when a request starts, because growing it means copying. On the chat workload that means about 4,153 tokens reserved per request against 554 used: 13.3% holds keys and values, and only 56 requests would fit where the desk ran 64. These shares are computed from the measured lengths, not run, and the vLLM paper measured 20.4% to 38.2% on its reimplementation of Orca.

**4. QUESTIONS.**
- "and its exact length, known in advance": even with the exact length, why was at most 38.2% used?
- "The server does not know how long the answer will be, only the most it may be": couldn't a server guess a length, reserve that, and copy only when it is wrong?
- "with a limit of 1,024, 46% of the room would be used (and 11 answers would be cut off)": is lowering max_tokens what operators of contiguous servers actually did?

**5. MISCONCEPTION.** That the 86.7% waste is mostly external gaps between requests (the word "fragmentation" suggests holes). On the page it is almost all reserved or internal room inside each request's own reservation.

**6. FOLLOW.** 5

---

## 2. Paging: how does vLLM stop the waste?

**1. LOST AT.** Main line: "By blocks, about 403 chat requests would fit in the desk's room at once (its 3,695 usable blocks, section 3...)". Why 3,695 and not the 3,696 just given? It is deferred to section 3, so I have to take it on trust. The bigger stumble is also in the main line, after the toy table: "and run the same way with a quarter of the memory (64 blocks of 64), it made 1,112 tokens per second, fewer than the 16 slots' 1,730 with all of it". I could not tell what that comparison proves. Slots with a quarter of the memory (4 slots) were not run, so the comparison is between unequal setups, and I had to stop and work out that its point is "preemptions cost throughput".

**2. UNEXPLAINED.**
- "3,695 usable blocks": the held-back block comes only in section 3.
- "Full blocks get names ... section 5 shows how": I am told names exist but not what they are for. This matters, because section 3 depends on it.
- "pages and page tables, owned by Virtual memory": the OS analogy. It is not needed, though a reader without OS background gets nothing from it.
- "limited to 16 running requests, so that both form the same batches": why identical batches matter only becomes clear two sentences later (batch invariance).
- "it preempted 488 times (section 4)": preemption is recalled only as "take caches away and rebuild them later" from the intro, and why the toy runs out is only partly explained ("admits a request on its prompt alone").
- "192 MiB of cache": I can derive it (16,384 tokens × 12 KiB), but the page does not.
- In the aside: "a shorter table's row is padded with block 0, whose positions the attention mask then hides". Block 0 may belong to another request (C took block 0 in the steps), and only the mask keeps a request from reading another's keys. That holds, but it is subtle.

**3. EXPLAIN BACK.** Paging cuts the cache room into equal blocks of 64 tokens and gives a request a new block, from anywhere, only when its last one fills. A per-request block table lists them in order, so position p is in table[p // 64] at offset p % 64, and attention reads through the table. Nothing is reserved; the only waste is the unfilled part of each last block (5.7% on chat). Equal blocks also end external fragmentation, so about 403 chat requests would fit against 56. On the toy, pages in the same memory ran 2.3 times as many requests and made 1.6 times the tokens, with answers exact when batches are equal. Different batches changed answers through lesson 2's batch invariance, not through the cache.

**4. QUESTIONS.**
- "The attention kernel reads each request's keys and values through its table, so the blocks need not be next to each other": does reading scattered blocks make vLLM's attention slower than reading one array? By how much? (The block-size aside hints at "small, scattered reads" but gives no measure.)
- "the toy admits a request on its prompt alone, so its requests later outgrew the blocks": does vLLM admit on the prompt alone too? If so, why not admit only when the whole max answer fits?
- "about 403 chat requests would fit in the desk's room at once": would the desk actually run 403, given the batch cap of 256 from lesson 3?

**5. MISCONCEPTION.** That paging makes the cache approximate, because 205 of 256 answers changed. The page does guard against this (control run, batch invariance), but 205 of 256 is a striking number placed right after "the cost". A second likely one: that vLLM, like the toy, copies the blocks into one contiguous tensor. Only the aside says it does not.

**6. FOLLOW.** 4

---

## 3. KV cache capacity: how many requests fit?

**1. LOST AT.** Main line: "vLLM keeps one block back (its null block, a placeholder that block-table entries point to when they stand for no real block, as for models whose attention skips old tokens...)". "Models whose attention skips old tokens" is new to me (sliding-window attention, presumably), and I cannot picture why a table would hold an entry that stands for no block. I can still accept "one block is never handed out" and go on.

The free-queue subsection is the more serious snag (main line): "When a request finishes or is preempted, its blocks keep their keys and values, and vLLM puts them in one free queue: named (full) blocks at the back, unnamed ones ... at the front." It relies on names, which section 2 mentioned and deferred to section 5. It also says "last block first" without a reason. I had to guess why the order matters: a request's first blocks are the ones most likely to be reused, because a later block is useless without the ones before it.

**2. UNEXPLAINED.**
- "models whose attention skips old tokens"
- "named (full) blocks", "takes that block back out of the queue, wherever it is": what a name is and how a match is found (section 5).
- "last block first": no reason given, here or in the section 6 aside.
- "lesson 1 printed 308": not in my lesson 1 summary, so I cannot check it.
- "each card holds its share of every layer's KV heads, so the room adds up" (At scale): splitting a model across cards (tensor parallel) has not been taught. One clause is enough to follow, but it is new.
- "a decode step reads 70.6 GB of them" (At scale): irrelevant to capacity, and I wondered why it is there.

**3. EXPLAIN BACK.** Capacity is the number of requests whose caches fit at once: usable blocks divided by blocks per request. A request of n tokens needs ⌈(n − 1) / 64⌉ blocks, because the last token is never fed back in. At a cap of 512 the room is 3,504 blocks, one held back, so 3,503 / 12 = 291 requests of 768 tokens. The measurement matched exactly: 291 ran untouched and every larger wave preempted N − 291. Freed blocks keep their contents in a free queue (full, named blocks at the back, partial ones at the front). New blocks come from the front, so a freed block is lost only when the front reaches it, unless a request with matching tokens takes it back first.

**4. QUESTIONS.**
- "its full blocks a1, a2 go to the back, last block first": why last block first?
- "the number that fits changes from step to step": so how does vLLM decide whether to admit one more request, when it cannot know the answer lengths?
- "the remaining memory holds about 6.4 million tokens of cache: about 786 users" (At scale): would the batch cap or compute stop an 8-GPU server before 786, as the cap of 256 stops the desk before 307?

**5. MISCONCEPTION.** That capacity is a fixed property of the card, such as "the desk serves 403 chat users". The page says it depends on lengths and changes step to step. Still, the headline formula, applied to an average (9.2 blocks) with a floor, invites treating it as fixed.

**6. FOLLOW.** 4

---

## 4. Preemption: what happens when the room runs out?

**1. LOST AT.** Main line: "The preempted request needs one block more than its own freed ones, so it waits until other requests finish and free theirs: in the wave of 292 about 54 steps at about 31 ms". The "54" and the "31 ms" come only from the aside, and so does the reason no other block frees up sooner (all 291 others already hold their 12th block). It is followable with the aside open, not without it.

**2. UNEXPLAINED.**
- "about 54 steps at about 31 ms" (main line; derived in the aside)
- "Rebuilding its cache then costs one token": I needed the free-queue mechanism from section 3 to believe this, and the main line does not say which token or why exactly one.
- "the priority policy" (aside): one mention, deferred to lesson 5.
- "its CUDA graphs come in steps of 16 above 256" (aside): why a batch of 280 is padded to a captured graph size is implied, not said.
- "FlashInfer" (fp8 aside): an attention kernel by context.
- "vLLM's metrics do not count resumed requests' hits" (aside): fine.

**3. EXPLAIN BACK.** When a running request needs a block and none is free, vLLM frees every block of the newest running request and puts it at the front of the waiting queue. When room returns, a prefill rebuilds whatever of its cache was taken meanwhile; with prefix caching, untaken full blocks are found again. The user sees the answer stop mid-sentence for seconds (1.8 s at 292, 6.2 s median at 384). The pause is the wait for room, not the rebuild. The whole wave makes fewer tokens per second (2.3% fewer at 292, 9.5% at 384), and in a steady loop above capacity a bigger cap gives preemptions rather than throughput (17.5% fewer).

**4. QUESTIONS.**
- "Above capacity, a bigger batch does not give more tokens per second; it gives preemptions": so should max_num_seqs be set to the capacity? How would an operator choose it when lengths vary?
- "In a steady closed loop it would be different: newcomers keep taking blocks from the front": in a real service, how often does a preempted request lose its blocks and pay a full recompute, and how long is that?
- "vLLM frees every block of the request that started last": why free all of its blocks rather than just one? Freeing one would leave the request unable to continue anyway, but the page does not say so.

**5. MISCONCEPTION.** That the preemption pause is the time to recompute the cache, so a faster GPU or swapping to CPU would cure it. The page corrects this ("The pause is a wait for room"; the swapping aside), but the first-time reader's instinct runs the other way.

**6. FOLLOW.** 4

---

## 5. Prefix caching: can requests share a cache?

**1. LOST AT.** None in the main line.

**2. UNEXPLAINED.**
- "SHA-256": a hash is defined, and the name is enough.
- "radix tree" (aside): defined in a parenthesis.
- "served from its KV cache on disk" (At scale): a cache on disk has not been introduced until section 6's offloading aside, and why reading from disk beats computing is not said.
- "2,056 tokens ... the system prompt's 2,048 and 8 of the template's role markers" against "about 2,084 tokens": 2,084 − 2,056 = 28 question tokens, which I had to work out.

**3. EXPLAIN BACK.** Prefix caching names each block once it is full and keeps it after its request ends. A request whose prompt begins with the same tokens points its block table at those blocks and computes only the rest. On the shared prompt workload, 32 blocks (2,048 tokens) were found, so the prefill fell from about 2,084 tokens to about 36. The first token came 9.17 times sooner at 1 user, and requests per second rose 5.67 times at 16 users, partly because long prefills stopped slowing everyone's decode steps. The name is a hash of the previous block's name and this block's 64 token ids. So a block matches only if every token before it matches, which is when its keys and values are the same. Shared text must therefore come first, and a date inserted early breaks every block after it.

**4. QUESTIONS.**
- "1 user, cache on: 15.5 ms (9.17× sooner), 3.08 (1.37×)": why does a first token 9 times sooner give only 1.37 times the requests per second at 1 user? (I can reconstruct it: 32 decode steps dominate a request. The page does not say.)
- "a key depends on every earlier token of the request": does it also depend on the position, and would the same system prompt at a different offset match? (It cannot occur here, since only starts match, but a curious reader wonders whether it is the same text or the same text at the same place that matters.)
- "56.3% of all input tokens ... were served from its KV cache on disk instead of being computed": how can a read from disk be cheaper than recomputing on a GPU?

**5. MISCONCEPTION.** That prefix caching reuses any repeated passage anywhere in a prompt (a shared document in the middle, say). It reuses only a shared start, block-aligned. The date example teaches this, but only for the beginning of the prompt.

**6. FOLLOW.** 5

---

## 6. Eviction: how long does a cached prefix stay?

**1. LOST AT.** Main line: "No filler size gave a partial hit: the prefix's 32 blocks went to the back of the queue together and sit side by side in it, so they go within 32 blocks of one another, two filler requests, a band that must fall between the fillers of 232 and 240 that were measured (inferred from seeing no partial hit)." I had to reread this three times. "Two filler requests" means "32 blocks is two filler requests' worth", and the reasoning ("the band is narrow, so we could miss it between two measured sizes") is compressed into an appositive chain.

**2. UNEXPLAINED.**
- "a block found by a prefix hit goes to the back of the queue again when its requests end": consistent with section 3, but "touch" in the aside is the only mechanism shown.
- "from 256 users": how 256 users relate to fillers of 128 to 256 requests (one request each?) is not said.
- "a little more than one room: the aside says why": the main line gives no reason.
- "KV cache use (the share of blocks held by running requests)": defined.
- "57.2% of 3,695 usable blocks, is 2,112 blocks, about 132 requests' worth": fine.
- "os.memfd_create" (aside): fine to skip.

**3. EXPLAIN BACK.** Eviction is erasing a cached block's name so that its memory goes to another request. Because freed blocks wait in the free queue and a hit sends a block to the back again, cached blocks are evicted least recently used first. Measured: a cached system prompt survived fillers handing out up to 3,712 new blocks and was gone after 3,840, about one room's worth (3,695 usable). The cache-use gauge never passed 57%, because only about 128 filler requests ran at once under the 2,048-token budget. The gauge counts finished requests' cached blocks as free, so how long a prefix lasts depends on blocks handed out since its last use, not on how full the cache looks.

**4. QUESTIONS.**
- "A cached prefix lives until enough new blocks have been handed out after its last use": can I pin a prefix (a system prompt every request uses), or is LRU the only policy?
- "C found none and took 141 to 142 ms": in a busy real service, how many seconds or minutes is one room's worth of blocks? I would like a rule converting blocks handed out into wall-clock time.
- "a hit renews it": if every request uses the system prompt, is it then effectively never evicted? (I think yes, but the page does not say it in those words.)

**5. MISCONCEPTION.** That a cache gauge well below 100% means the prefix cache is safe. The page attacks this directly. A second one: that "LRU" holds strictly for every block, when unnamed partial blocks go to the front and are reused first (the summary's "the oldest is reused first" smooths over this).

**6. FOLLOW.** 3

---

## Summary for later

Clear and consistent with the sections. One small mismatch: "Eviction: free blocks queue in the order they were freed and the oldest is reused first (LRU)" leaves out that unnamed partial blocks go to the front and are reused first, which sections 3 and 6 rely on. Every formula was taught in the main line.

---

## The three places most likely to make a newcomer give up

1. **Section 6, first two paragraphs.** Filler sizes, blocks handed out, the inferred no-partial-hit band ("so they go within 32 blocks of one another, two filler requests, a band that must fall between...") and then the gauge arithmetic (two prompts per step, 64 steps, 128 running, 57.2% = 2,112 blocks) come in one dense run. The key idea, "a gauge's free counts cached blocks; a prefix's life is measured in blocks handed out", is buried at the end.
2. **Section 3's "Where freed blocks go".** It uses names, which section 5 defines, and gives the "last block first" and front/back rules without their reason. Section 4's "rebuilding costs one token" then depends on all of it.
3. **Section 2, the paragraph after the toy table.** The quarter-memory comparison against full-memory slots, 488 preemptions, and 205 of 256 answers changed are three digressions in a row. The last one could make a reader doubt the paged cache, just after learning it.

## The single change that would help most

Move the naming of blocks forward to section 2, where "Full blocks get names" now only points ahead. In two sentences, say that the name is a hash of the previous block's name and its 64 tokens, so a block matches only when every token before it matches. Then the free queue's rules in section 3, and their reason ("last block first, so a request's first blocks, the ones most likely to be shared, stay longest"), read as consequences rather than rules to memorise, and sections 4 and 6 lean on something already understood. Section 5 can then focus on what prefix caching buys and how to lay out prompts.
