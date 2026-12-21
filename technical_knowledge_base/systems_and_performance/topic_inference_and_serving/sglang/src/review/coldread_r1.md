# Cold read, lesson 7 (SGLang), text_v1

Reader: the stated ML engineer who knows only lessons 0 to 6's summaries.

## Where we are / the puzzle / the two opening figures

1. LOST AT: None in the main line. A small stumble in the first figure's caption: "these three, the first sent in their wave, wait 1.7 to 2.0 s" (wait for what: their first token, or the pause after it? The figure's own step list is not in the text, so the caption is all I have).
2. UNEXPLAINED: "KV room" (lesson 4 taught "cache room"; I assume the same thing but the page never says so); "a separate run of the same setup, src/code/l7_waves.py" (a file name, harmless); "--gpu-memory-utilization 0.9" is known from lesson 4.
3. EXPLAIN BACK: The course so far used only vLLM. This lesson runs SGLang 1.0.1, the other widely used open-source engine, on the same card with the same model. At 64 users both make about the same tokens a second, but vLLM's answers pause about 12 times for over 100 ms while SGLang's pause once, for about 983 ms, right after the first token, and SGLang's first token comes much later (1,073 against 383 ms). On 64 chat turns sent one at a time SGLang served 79.5% of prompt tokens from its cache, vLLM 74.5%. The lesson asks why, and what a different engine decides differently.
4. QUESTIONS:
   - "each SGLang answer paused once, for about 983 ms, right after its first token": why right after the first token and never again? (Answered in section 6, so fine as a hook.)
   - "both using the same attention code: FlashInfer": vLLM's default here is FlashAttention 2 (lesson 6); does switching it change the numbers I learned in lessons 3 to 6?
5. MISCONCEPTION: that the lesson is a benchmark to pick the winner engine, rather than a study of decisions.
6. FOLLOW: 5.

## 1. The SGLang runtime

1. LOST AT: main line, "SGLang keeps back about 7.3 GiB of the card for its activations and CUDA graphs ..., sized from its prefill chunk of 4,096 tokens, and gives the rest after the weights to the cache: its static memory fraction was 0.772 of the card." Two things are missing: what the "static memory fraction" is (defined only in the aside and the end table: (weights + KV pool) over the card's memory), and what SGLang's "prefill chunk" is (is it the same as lesson 5's token budget? It is explained only in section 5). I also cannot check the arithmetic: no summary gives the RTX 5090's total memory. Second stumble: "vLLM takes 90% and measures what its steps use": what does "measures what its steps use" mean (a trial run at start-up?).
2. UNEXPLAINED: "static memory fraction" (main line, defined only in the aside); "prefill chunk of 4,096 tokens"; "measures what its steps use"; "The roof of lesson 3, the weights read once per step" (see misconception: lesson 3's "compute roof" was the arithmetic rate, 220.7 TFLOP/s; the weights' read was lesson 0's "memory floor"); in the aside, "1.5 MB per token of the prefill chunk" (why that much per token?) and "a share for parallelism"; "the world's canonical numbers (numbers.json ...)": "the world" is never introduced in any summary (also "the world's help-desk rules", "the world's chat workload", "the edit workload" in section 2's aside); At scale: "mixture-of-experts" (named only), "prefill and decode on separate machines" (why separate?).
3. EXPLAIN BACK: SGLang's server (SRT) is three processes talking by ZeroMQ messages: the TokenizerManager takes HTTP and makes tokens, the Scheduler runs the loop, owns the KV cache and runs the model, and the DetokenizerManager turns token ids back into text. On the desk it uses FlashInfer attention, keeps 175,512 tokens of KV room against vLLM's 236,544 because it holds back about 7.3 GiB for activations and CUDA graphs, and hands out KV room one token's slot at a time instead of blocks of 64. With one user both engines take about 9.5 ms per token, because both read the weights once per step. So every difference later comes from decisions, not from a faster engine.
4. QUESTIONS:
   - "SGLang keeps back about 7.3 GiB of the card": can I give that memory back to the cache, and would SGLang then fit the 256 users it later fails to fit (section 6's aside)? The page never says which flag sets it or why the default is so cautious.
   - "Page size 1: SGLang's pool hands out KV room one token's slot at a time": what does a page of one token cost (bookkeeping, attention kernel speed)? If it is free, why does vLLM use 64? Section 3 shows only what it gains.
   - "SGLang moves detokenizing out of the front end into a process of its own" (aside): what does that buy?
5. MISCONCEPTION: "roof" here means the memory read per step, while lesson 3 taught "compute roof" as the arithmetic rate; a newcomer will think the two engines are compute-bound at one user, or will be confused about which roof is meant. Also "Same roof, different scheduler" suggests every difference is the scheduler, while sections 2, 3 and 7 are about the cache and the router.
6. FOLLOW: 4.

## 2. The radix cache

1. LOST AT: main line, "It matches all 323 tokens of turn 1's prompt; the trace's answer is not the 8 tokens the model wrote, so the walk stops at the end of the prompt and that node is split there." The main line has not said that the trace's assistant turns are scripted in advance and that each request asks for only 8 answer tokens; both are only in the closed aside on the trace (the figure caption gives neither). Without them the sentence reads as a contradiction (why would the next turn not contain the model's own answer?).
2. UNEXPLAINED: "prefix tree" is assumed (fine for a CS-literate engineer), but the definition first says "edges carry whole runs of tokens" and then "Each node holds a run of token ids": edges or nodes?; "KV pool" (only implied by section 1's "pool"); "all but the answer's last token, whose KV was never computed" (why never? I can work it out from lesson 1, the last sampled token is never fed back, but the page does not say it); "Here the first to go are the model's turn-1 answers": "here" suggests this trace evicted, yet section 3 says the same run evicted nothing.
3. EXPLAIN BACK: SGLang's prefix cache is a radix tree whose nodes hold runs of token ids and the slot numbers where those tokens' keys and values sit in the GPU pool. A new prompt walks from the root; where the match ends inside a node, the node is split in two by cutting its slot list, nothing moves on the GPU. A finished request's prompt and answer are inserted; nodes on a running request's path are locked so they cannot be evicted; when the pool is full, the least recently used unlocked leaf goes first. Reuse is min(longest cached prefix, prompt length minus 1), because the last prompt token must run to give the first new token's scores; vLLM caps the same way.
4. QUESTIONS:
   - "the trace's answer is not the 8 tokens the model wrote": in a real chat the next turn resends the model's own answer; does the tree then reuse the answer too, so real chat reuse is higher than 79.5%? (The 2-request aside hints yes, but the main line never says what happens in real traffic.)
   - "the least recently used leaf ... is freed": does evicting a leaf free all of its tokens at once, however long it is? (Answered in section 3; here it is a natural question.)
   - "a few bytes a token, kept by the Scheduler": for a long-running server, how big does the tree get on the CPU, and does the walk get slow?
5. MISCONCEPTION: that the second turn's miss on the answer is normal chat behaviour, i.e. that a tree never reuses answers.
6. FOLLOW: 4.

## 3. Radix tree against hash blocks

1. LOST AT: None in the main line; the scarce-cache paragraph is dense but complete. Mild stumble: "With room for only about 4,000 tokens": the reader wonders whether any real server is ever this scarce; the page does not say what real situation it stands for.
2. UNEXPLAINED: "the 14 tokens of the chat template" (fine, but why 1,017 for a "1,000-token" document is left to guess: 1,000 + template + question?); "the formula below predicts 25,472 from the trace's own token ids" (clear enough); aside terms "--num-gpu-blocks-override", "usage.prompt_tokens_details.cached_tokens" (aside, harmless).
3. EXPLAIN BACK: vLLM names each full block of 64 tokens by a hash of its tokens and all before it, so it can reuse only whole blocks; the tree reuses to the exact token. On the conversations trace with room, SGLang reused 79.5% of prompt tokens, vLLM 74.5% with blocks of 64 and 78.4% with blocks of 16: the difference is the part-filled last block, about 27 tokens a request. With a cache of about 4,000 tokens the order reversed (36.9% against 46.3%), because vLLM frees a finished request's blocks tail first and reuses the oldest block one at a time, so document starts survive, while SGLang frees whole leaves, here whole 1,000-token documents. So the two find the same prefixes and differ in what they throw away.
4. QUESTIONS:
   - "vLLM, blocks of 16: 78.4%": if 16 reuses more, why is 64 vLLM's default on this card? What do smaller blocks cost?
   - "The tree could split a node to free part of it; it does not." (aside): why not, if it would have won the scarce case?
   - "SGLang's hits were all or nothing": would a real chat workload (many short shared turns, not 1,000-token documents) ever hit this, or only long documents under memory pressure?
5. MISCONCEPTION: that vLLM keeps the document start because it is smarter about prefixes; it is a side effect of freeing tail blocks first into a queue.
6. FOLLOW: 4.

## 4. Cache-aware scheduling

1. LOST AT: main line, "the order in which waiting requests are admitted into prefill batches": "prefill batch" is SGLang's term and is defined only in section 5; a reader coming from lesson 6 knows only vLLM's mixed steps. Second stumble, main line: "a request with nothing cached can be overtaken by later ones that hit, which is why SGLang bounds it." Bounds what, and how? The aside then says bounded LPM exists because "Matching every waiting request costs CPU time", which is a different reason: starvation or CPU cost?
2. UNEXPLAINED: "prefill batches"; "dfs-weight walks the tree depth first" (CS term, acceptable); "bounds it"; "held back for that round" (what is a round: one prefill batch?).
3. EXPLAIN BACK: SGLang can order its waiting queue: fcfs keeps arrival order, lpm puts first the requests with the most tokens already cached, dfs-weight admits groups sharing a branch together. With lpm, requests that share an uncached 32-token start with one ahead are held back so the shared part is computed once. On 96 questions about 8 documents with a cache of about five documents, fcfs reused 45.9% in 6.0 s, lpm 87.5% in 1.7 s, dfs-weight 86.6% in 1.5 s, near the 88.5% ceiling; vLLM in arrival order 59.9%. Even with room lpm won (85.5% against 77.5%) by not computing one document side by side in the same batch; past 128 waiting, lpm orders only 64 at a time and fell behind dfs-weight.
4. QUESTIONS:
   - "vLLM 0.35.0 admits in arrival order": why does vLLM not offer a cache-aware order, and does vLLM also compute one document several times side by side in one step?
   - "past 128 waiting requests it orders only 64 at a time": why does dfs-weight not have the same limit (it reached 90.8% at 192)?
   - "a request with nothing cached can be overtaken by later ones that hit": how long can such a request wait, and is there a guarantee it starts?
5. MISCONCEPTION: that bounded LPM is the starvation guard (the main line suggests it), when the aside says it limits CPU cost.
6. FOLLOW: 4.

## 5. Prefill-first scheduling

1. LOST AT: None in the main line. The figure is a drawing whose steps are not in the text, but the three bullets carry it.
2. UNEXPLAINED: "on the desk's FlashAttention 2 it pays the extra price lesson 6 measured": does SGLang on FlashInfer, or vLLM on FlashInfer, pay a mixed-step price too? (Lesson 6 gave FA2 about 25 ms and Triton 1.6 ms; FlashInfer's is never given); "except for requests that ask for log-probabilities ..., which are never mixed" (why?); "max_prefill_tokens (16,384) is a second, looser limit" (aside).
3. EXPLAIN BACK: SGLang's default loop first tries to build a prefill batch of waiting prompts or pieces, up to 4,096 new tokens and the free KV room, and runs it alone; only when there is nothing to admit does it run a decode step for every running request. vLLM puts decodes and prompt pieces into one step within 2,048 tokens. So with SGLang's default the running streams get no token during a prefill batch, and the new request's first token comes out of it; with --enable-mixed-chunk SGLang mixes like vLLM, except for requests asking for log-probabilities. Prefill-first gives rare long pauses; mixing gives no pause but slower steps.
4. QUESTIONS:
   - "Prefill-first scheduling (SGLang's default)": why did SGLang choose this as the default? The page gives the rule and its cost, not the reason it was chosen (bigger decode batches? throughput? simpler kernels?).
   - "a single pause is never longer than one such batch. A burst of prompts makes several pauses in a row.": several pauses in a row with no token between them is one long pause for the stream; so is the pause bounded or not? (Section 6's 983 ms is eight batches.)
   - "which are never mixed": why are log-probability requests excluded?
5. MISCONCEPTION: from the "Tempting, but wrong" box, that a stream's pause is capped at one 4,096-token batch; the check-yourself and section 6 show it is as many batches as are waiting.
6. FOLLOW: 4.

## 6. The first-token and stutter trade

1. LOST AT: main line, "SGLang keeps each wave packed (its 64 streams decode together and end together) and runs the wave's 64 prompts as 8 prefill batches of 4,096 tokens in a row: first token 1,073 ms, because most prompts wait for the batches ahead of them, then one pause of about 983 ms right after the first token". I can follow the words but cannot check the numbers: the page never says how long one 4,096-token prefill batch takes (I can estimate about 240 ms from lesson 1's 0.059 ms per prompt token, so 8 batches are about 1.9 s, but the page does not do it). This is the answer to the lesson's puzzle and it is asserted, not computed. Similarly "an answer has on average 11.9 gaps of over 100 ms": why about 12 (64 × 512 / 2,048 = 16 steps)?
2. UNEXPLAINED: "gaps (the time between two tokens of one stream)": is this lesson 1's ITL? The page never says; "p99 gap" pools every gap of every stream (defined only in the aside); "few requests are decoding at once" at 8 requests a second (by lesson 5's Little's law, 8 a second × about 3.5 s is about 28 decoding at once: is 28 "few"?); At scale: "B200", "B300", "DeepSeek-V4-Pro" (named; fine).
3. EXPLAIN BACK: Five servers got the same requests. At random arrivals, 8 a second, SGLang's default gave the first token a little sooner than vLLM on the same attention code (52.7 against 59.0 ms median) but made the streams pause longer (p99 gap 72.1 against 39.2 ms, longest 142 against 72), because a prompt run alone finishes sooner and every stream waits through it. vLLM on FlashAttention 2 barely changed, and SGLang with mixed steps gave vLLM's numbers, so the step rule, not the engine or the attention code, decides. In a 64-user closed loop, requests come in waves: vLLM spreads each wave over 2,048-token steps (first token 383 ms, about 12 pauses of about 128 ms per answer), SGLang runs the wave's prompts as 8 batches (first token 1,073 ms, then one pause of about 983 ms, then smooth). The p99 gap hides SGLang's single pause, so report the longest gap too.
4. QUESTIONS:
   - "SGLang with mixed steps gives 61.1 ms to first token and a p99 gap of 39.8 ms, vLLM's numbers.": but its first-token p99 is 144 ms (150 with chunk 2,048) against vLLM's 120, and its longest gap 86 and 109 against 72. Why are those worse, and is it then really "vLLM's numbers"?
   - "first tokens 6.3 ms sooner (52.7 against 59.0 ms)" with "Timings rough" and 3 repeats: is a 6 ms difference real or noise? No spread is given.
   - "SGLang 4,294 tokens/s, first token 4,175 ms, with at most 228 requests running at once" (aside): if I raise SGLang's memory share, does it catch up at 256 users?
5. MISCONCEPTION: that SGLang streams more smoothly overall because its p99 gap is 12.9 ms at 64 users (the page warns against this, good); and the opposite one, that "the step rule decides" means everything else is equal, when the 256-user row shows KV room deciding.
6. FOLLOW: 3 (two dense tables, the controls, and the closed-loop paragraph carry the puzzle's answer without the step arithmetic).

## 7. Cache-aware routing

1. LOST AT: main line, "The pressure guard. When two candidates' uncached tokens are within 1,024 of each other, the busier one loses if its waiting uncached prompt tokens exceed the other's by more than 1,024 and are more than 1.5 times them." Two different quantities are both called "uncached tokens": the new request's tokens each replica would still compute, and the replica's queue of other requests' prompt tokens not yet computed. I had to read it three times; the figure's steps are not in the text to help. Earlier stumble: "gets from each replica a report of its load and of the blocks its cache holds": SGLang has page size 1 (section 1), so what "blocks"?
2. UNEXPLAINED: "the blocks its cache holds" (for SGLang); "load" (measured how: running requests, waiting tokens?); "the less loaded" in power of two choices (by which measure?); why the gate is 1,024 tokens and the ratio 1.5; "keeps at most max(8, 5% of the replicas), capped at 32" (aside: why a cap?).
3. EXPLAIN BACK: With several replicas each has its own cache, so round robin sends a conversation's next turn to a replica without its history about half the time. SGLang's router sends a request only among replicas that hold at least 1,024 tokens of its prompt, and among those picks the one with the fewest tokens left to compute. If two candidates are within 1,024 tokens of each other, a much busier one (its waiting work more than 1,024 tokens and 1.5 times the other's) loses. Without any candidate it picks the less loaded of two random replicas. So a large cache saving decides, and load breaks near-ties.
4. QUESTIONS:
   - "To A. ... A's queue grows; the guard acts only between candidates that would cost about the same." (check-yourself answer): by my count A means 200 + 9,000 = 9,200 tokens ahead and B 5,200 + 1,000 = 6,200; B would answer sooner. Is the router then making a bad choice here, and why is it designed so?
   - "Only replicas whose cache matches at least 1,024 tokens of the prompt are candidates": why 1,024? With chat turns of 320 to 954 tokens the router ignores the cache entirely; can I lower it, and what does that risk?
   - "gets from each replica a report ... of the blocks its cache holds": does the router keep its own copy of every replica's tree, how fresh is it, and what if it is stale?
5. MISCONCEPTION: that "uncached tokens" in the pressure guard means the same as in "Least work first", so the guard compares the request's own cost twice.
6. FOLLOW: 3.

## Summary for later

1. LOST AT: None; it restates the sections faithfully and the "when each engine wins" table is useful.
2. UNEXPLAINED: "a stream's pause (SGLang default) = one decode step + the prefill batches run before the next" is new as a formula here; the body never used it to compute the 983 ms.
3. EXPLAIN BACK: SGLang runs the same model on the same per-step read as vLLM, with fewer tokens of KV room handed out one at a time; its radix tree reuses to the token, vLLM's hashed blocks to the last full block, while under a scarce cache vLLM's block-by-block eviction keeps more; ordering the queue by cached prefix (lpm, dfs-weight) computes each shared document about once; SGLang's default runs prompts in steps of their own, giving slightly sooner first tokens and longer pauses, and mixing makes it match vLLM; a cache-aware router lets large cache savings decide and load break near-ties. Which engine wins depends on the promise and the traffic.
4. QUESTIONS:
   - "256 users on one card: vLLM": is that the engine or SGLang's default memory reserve, which a flag could change?
   - "Chat turns, cache with room to spare: SGLang (by a little)": with real (not scripted) answers, is the gap bigger?
5. MISCONCEPTION: that the table ranks engines, when several rows depend on a setting (memory share, schedule policy, mixed chunk) rather than the engine.
6. FOLLOW: 5.

## The three places most likely to make a newcomer give up

1. Section 7, the pressure guard sentence: two different "uncached tokens" in one sentence, plus "blocks" for an engine that has no blocks, with the figure's steps not in the text.
2. Section 6, the closed-loop paragraph and its tables: the answer to the lesson's own puzzle (1,073 ms first token, one 983 ms pause, about 12 pauses of 128 ms for vLLM) is asserted from waves and batch counts but never computed from a step time, and the "vLLM's numbers" claim for SGLang mixed glosses over its worse first-token p99 and longest gap.
3. Section 2, the second-turn step: "the trace's answer is not the 8 tokens the model wrote" depends on the closed aside's scripted answers and 8-token replies; read in order it looks like a contradiction, just as the reader is building the tree in their head.

(Runners-up: section 1's "static memory fraction" and "prefill chunk" before they are defined, and "roof" meaning the memory read when lesson 3 taught "compute roof" as the arithmetic rate; "the world" used several times and never introduced.)

## The single change that would help most

In section 6, add a short worked count for the closed loop: one 4,096-token prefill batch takes about X ms on the desk (from lesson 1's per-prompt-token cost), so a wave's 64 prompts are 8 batches of about X ms; a prompt in batch k gets its first token after k batches and then waits for the remaining 8 minus k, which gives the 1,073 ms median first token and the 983 ms median pause; and for vLLM, 64 × 512 = 32,768 prompt tokens over 2,048-token steps of about 128 ms, which gives the repeated 128 ms gaps. That turns the puzzle's answer from a reported result into something the reader can compute with the summary's own formula, and it is the one place the whole lesson hinges on.
