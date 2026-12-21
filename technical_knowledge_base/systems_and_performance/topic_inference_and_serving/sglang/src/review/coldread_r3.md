# Cold read, lesson 7 (SGLang), text_v3

Reader: ML engineer, knows only the summaries of lessons 0 to 6. The figures' drawings are not in the text (no step lists appear for any figure), so figure elements are judged only from their captions.

## Where we are (intro, puzzle, figures 1 and 2)

1. LOST AT: None in the main line. The nearest stop: "a vLLM answer paused for over 100 ms 11.9 times on average": the page never says what a normal gap is at 64 users (lesson 3's summary gives 18.3 ms per token at 64 users, so the reader can guess, but has to look back).
2. UNEXPLAINED: "the third wave (the loop in its steady state)" (why the third, and what makes it steady); "red marks a gap of 100 ms or more" (why 100 ms is the threshold); "src/code/l7_waves.py" (harmless); "the same within 2%" (fine).
3. EXPLAIN BACK: Lessons 0 to 6 built one engine, vLLM; this lesson runs a second, SGLang 1.0.1, on the same card with the same model. With 64 users both make about the same tokens a second, but vLLM's answers pause about 12 times for over 100 ms, while most SGLang answers pause once, for about a second, right after their first token, and SGLang's first tokens come about three times later. On a chat trace sent one at a time SGLang reuses 79.5% of prompt tokens from its cache, vLLM 74.5%. The lesson will name 7 ideas, from SGLang's runtime to a router in front of replicas.
4. QUESTIONS:
   - "Tokens a second: 3,317 and 3,251, the same within 2%." Why would two engines that schedule so differently make the same throughput? Is it because they do the same total work?
   - "about 9 in 10 SGLang answers paused once, right after their first token": why right after the first token, and why not the other 1 in 10?
   - "Which engine is faster": faster by which measure? The puzzle already shows the answer depends on the metric, which is the point, but a reader may wonder if one metric is meant.
5. MISCONCEPTION: SGLang is slower (its first tokens are three times later), so vLLM is the better engine.
6. FOLLOW: 4.

## 1 The SGLang runtime

1. LOST AT: main line, "It sets a static memory fraction, 0.772 here, and applies it not to the card but to the memory free before loading": where 0.772 comes from is only in the aside, and why it matters that it is applied to free memory rather than the card is not said in the main line (the aside's "the setting is a plan, applied to less than the whole card" is the explanation). A smaller stop just before it: "SGLang's pool hands out cache room one token's slot at a time": "pool" is not defined yet (it appears as "KV pool" in section 2), and "slot" here means one token's place in the cache, while lesson 3 and 6 used "slot" for a request's row in the batch or GPU tables.
2. UNEXPLAINED: "pool"; "one token's slot" (new sense of slot); "static memory fraction" (defined only in the aside and the final table); "the prefill chunk" and "prefill batch" (forward reference to section 5, with a short gloss); "weights (14.3 GiB)" against lessons 0 and 1's "14.14 GB" per step and the closing "14.1 GB": GiB against GB and total weights against multiplied weights are not reconciled, so the numbers look inconsistent; "sizes its cache after a trial step at start-up" (lesson 4's summary does not mention a trial step); in the At scale block (main line): "prefill and decode on separate machines", "mixture-of-experts", "decode measured on 9 of the 12 machines".
3. EXPLAIN BACK: SGLang's server has three processes joined by ZeroMQ messages: the TokenizerManager (HTTP and text to tokens), the Scheduler (loop, KV cache, model on the GPU) and the DetokenizerManager (tokens back to text). On the desk it uses FlashInfer attention, keeps 175,512 tokens of cache room against vLLM's 236,544, and hands out cache one token at a time instead of in blocks of 64. Its cache room is smaller because it keeps 7.0 GiB back for activations and CUDA graphs, sized by its 4,096-token prefill chunk, and applies its 0.772 fraction to the memory free before loading. With one user both engines take the same time per token (9.48 against 9.53 ms on FlashInfer), because both are limited by one read of the weights per step, so every difference later comes from a decision, not from the engine being faster.
4. QUESTIONS:
   - "Cache room: 175,512 tokens ... against vLLM's 236,544 on the same card": what does SGLang lose by having 26% less cache room? (Answered only in section 6's closed aside, 256 users.)
   - "The rest ... 7.0 GiB, is kept back for activations and CUDA graphs": vLLM keeps back much less; is SGLang's 7 GiB really used, or is it a safety margin that wastes room?
   - "Page size 1: SGLang's pool hands out cache room one token's slot at a time": does one slot per token cost anything (a longer table per request, slower attention over scattered slots), since vLLM chose 64?
5. MISCONCEPTION: that "slot" here is the same as lesson 6's slot (a request's row), or that the 14.3 GiB of weights means each step reads more than the 14.14 GB the course has used.
6. FOLLOW: 4.

## 2 The radix cache

1. LOST AT: main line, "When it finishes, its prompt and answer (all but the answer's last token, whose KV was never computed) go into the tree as one node.": the reason the last token's KV was never computed is left to the reader (it is sampled but never fed back as input); a reader from lesson 1 can work it out, but has to stop. Also, "a radix tree, a prefix tree whose entries each hold a whole run of tokens" assumes the reader knows what a prefix tree is; the next sentences ("A path from the root spells a token sequence") rescue it.
2. UNEXPLAINED: "prefix tree" (trie) as a data structure; "its key" and "its value" (tree key and value, in a lesson where key and value otherwise mean attention's keys and values); "KV pool"; "slot numbers"; "least recently used leaf" (LRU is known from lesson 4, leaf is defined in the same sentence: fine).
3. EXPLAIN BACK: SGLang's prefix cache is a radix tree: each node holds a run of token ids and the slot numbers where those tokens' keys and values sit in the GPU pool, and a path from the root spells a cached sequence. A new prompt walks from the root; where the match ends inside a node, the node is split (only the slot list is cut, nothing moves on the GPU), and the shared beginning is kept once. A finished request's prompt and answer are inserted; nodes on a running request's path are locked so they cannot be evicted; when the pool is full, the least recently used unlocked leaf is freed. Reuse equals the longest cached prefix, capped at prompt length minus 1, because the last prompt token's pass gives the first new token's scores.
4. QUESTIONS:
   - "When it finishes, its prompt and answer ... go into the tree": is a prompt only findable after its whole request finishes, or already after its prefill? This matters for section 4 (requests held back so they "find it in the tree next time").
   - "Each node holds a run of token ids ... and the numbers of the slots": how long does a walk take for a long prompt, and is the tree on the CPU (the Tempting line says the Scheduler keeps it, so presumably yes)?
   - "In a real chat the next turn resends the model's own answer, and the tree would reuse it too" (aside): does the resent answer always come back as the same token ids?
5. MISCONCEPTION: that the tree's "key" and "value" are attention's keys and values (the Tempting line warns that the tree does not hold the KV, but the word clash remains).
6. FOLLOW: 4.

## 3 Radix tree against hash blocks

1. LOST AT: main line, "With room for only about 4,000 tokens (48 questions about 8 documents of 1,000 tokens, in a shuffled order), the order reversed": the main line does not say whether these questions were sent one at a time (only the aside says "Requests one at a time"); since section 4 sends a similar trace all at once, the reader has to guess.
2. UNEXPLAINED: "(median of the 16 first turns: SGLang 308)" (unclear what is being taken the median of, and why only SGLang's); the figure caption's "of 16 (FlashAttention 2)": does the blocks-of-64 run use FlashInfer or FlashAttention 2? "1,017 tokens" for a "1,000-token" document (template plus document, not said); "8 partial hits ... of 640 to 896 tokens".
3. EXPLAIN BACK: vLLM names each full 64-token block by a hash of it and everything before it, so it reuses only whole blocks; SGLang's tree reuses to the exact token. On the chat trace with room, SGLang reused 79.5% against vLLM's 74.5% (78.4% with blocks of 16): the difference is each prompt's last part-filled block, about 27 tokens a request, and the formula floor(reused ÷ B) × B predicts vLLM's count exactly. With a scarce cache the order reversed (36.9% against 46.3%), because vLLM frees a finished request's blocks tail first and reuses the oldest free block, one block at a time, so document starts survive, while SGLang frees whole leaf nodes, so a 1,000-token document node goes all at once. Both find the same prefixes; they differ in what they throw away.
4. QUESTIONS:
   - "The tree could split a node to free part of it; it does not." (aside): why not, when the split operation already exists for matching?
   - "a larger block means a shorter block table per request and fewer block hashes to compute and look up, which is the likely reason (not measured here)": so does page size 1 cost SGLang anything measurable that offsets the 27 tokens?
   - "vLLM had as many whole-document hits (18 ...) and 8 partial hits besides": is the scarce-cache result about the tree, or about SGLang's eviction policy only? Would SGLang with partial eviction match vLLM?
5. MISCONCEPTION: that page size 1 is why SGLang loses with a scarce cache (it is the whole-node eviction, not the page size).
6. FOLLOW: 4.

## 4 Cache-aware scheduling

1. LOST AT: main line, "a request that shares its first 32 tokens with one ahead of it is held back for that batch, so the shared part is computed once and the others find it in the tree next time": how the scheduler knows two waiting requests share 32 tokens when neither is cached is not said, and "next time" collides with section 2, where a request enters the tree only "when it finishes". Is a held-back request waiting for the other's whole answer, or only its prefill?
2. UNEXPLAINED: "dfs-weight walks the tree depth first" ("depth first" assumed; what the "weight" is, not said); "32 tokens or fewer" and "its first 32 tokens" (why 32); "the ceiling 88.5%" (how computed: each document once, stated, but not the arithmetic); "to bound the work of matching every waiting request against the tree" (how costly is that work?); in the aside: "competition_opportunity", "the shared prefixes at risk of eviction to reach 1.5 times the pool" (opaque, but optional).
3. EXPLAIN BACK: SGLang's schedule policy sets the order in which waiting requests enter prefill batches: fcfs keeps arrival order, lpm puts first the requests with the most tokens already cached, dfs-weight admits whole groups sharing a branch together; lpm also holds back requests that share an uncached beginning with one ahead, so it is computed once. On a burst of 96 document questions with room for about five documents, lpm reused 87.5% against fcfs's 45.9% and finished 3.5 times sooner, close to the 88.5% maximum; with room to spare lpm still won (85.5% against 77.5%) because arrival order puts several questions about one document in the same batch. Past 128 waiting requests lpm falls back to arrival order to bound its matching work, so a 192-question burst reused only 77.9%, while dfs-weight, which has no fallback, reached 90.8%. lpm can starve a request with nothing cached; hrrn ages requests but also falls back past 128.
4. QUESTIONS:
   - "dfs-weight has no fallback and sorted the whole queue": if matching 128+ requests against the tree is costly enough to bound lpm, why does dfs-weight not need the bound, and why is lpm the one people pick?
   - "The cache-aware orders reused nearly twice as much and finished about 3.5 times sooner": what does reordering cost the requests that are pushed back (whose first token gets later)? Only the last answer is reported.
   - "vLLM 0.35.0 admits in arrival order": can a vLLM user get any of this benefit, for example by sorting requests on the client?
5. MISCONCEPTION: that lpm helps under ordinary steady traffic; the gains are from bursts of shared, uncached prefixes (the check-yourself covers this, but only behind a click).
6. FOLLOW: 3.

## 5 Prefill-first scheduling

1. LOST AT: None in the main line. The pause rule, its strip and the worked instance are clear.
2. UNEXPLAINED: "activation memory" (known from training, fine); "in the free cache room" (fine); "(the source gives no reason at that line)" leaves the log-probability rule unexplained, but honestly.
3. EXPLAIN BACK: In SGLang's default loop, each turn first tries to build a prefill batch of up to 4,096 new prompt tokens and runs it alone; a decode step for all running requests runs only when there is nothing to admit. So a running stream's pause is one decode step plus every prefill batch that runs before its next decode step, and the pieces of a long chunked prompt run back to back, so chunking caps each batch's size, not the pause (a 20,000-token prompt pauses every stream for 5 batches). vLLM instead mixes prompt pieces into the decode step within its 2,048-token budget; SGLang can do the same with --enable-mixed-chunk, except when a request asks for log-probabilities. Prefill-first gives rare long pauses and a sooner first token; mixed steps give no pause but slow every step that carries a prompt.
4. QUESTIONS:
   - "a batch of prompts alone is one large matrix multiply that keeps the GPU's arithmetic busy": lesson 3's selective batching stacks a mixed step's prompt and decode tokens into one matrix multiply too; why is a prompt-only batch better for the arithmetic?
   - "by default no decode step is put between two prefill batches": why is that the default, when a decode step between pieces would cost only about 12 ms and cut the pause? (The aside names --prefill-decode-interval but not the reason for 0.)
   - "a 20,000-token prompt pauses every stream for 5 batches": how long is a 4,096-token batch on the desk? (Section 6 gives about 251 ms; the reader can estimate 4,096 × 0.059 ms from lesson 0 but is not told to.)
5. MISCONCEPTION: that chunked prefill in SGLang works as in lesson 5 (short stutters); the page warns against exactly this.
6. FOLLOW: 5.

## 6 The first-token and stutter trade

1. LOST AT: main line, "SGLang keeps each wave packed (its 64 streams decode together and end together) and runs the wave's prompts as prefill batches in a row": why SGLang's streams start and end together while vLLM's waves spread is not explained in the main line (it follows from prefill-first: all 64 prompts are read before any decode step, so all 64 start decoding in the same step; in vLLM each stream starts decoding when its piece is done), and the aside only measures the spread (1.8 s against 27 ms).
2. UNEXPLAINED: "the first-sent prompt alone (first token about 48 ms)" (why the first prompt gets a batch of its own: only the section 5 check-yourself answer says it arrived alone); "about 251 ms apart" and "about 128 ms each" (the step times are stated, not derived; the aside gives the 128 ms reason); "Its larger cache (230,790 tokens, static fraction 0.868, from the smaller chunk)"; "(why, not measured here)" for the mixed tails; "the average stream sees about half of them" (reason left to the reader).
3. EXPLAIN BACK: The trade is between a new request's time to first token and the running streams' gaps: prefill-first makes streams pay with a pause, mixed steps with slower steps. At random arrivals of 8 a second, on the same attention code, SGLang's default gave first tokens a little sooner (52.7 against 59.0 ms) and gaps about twice as long (p99 72.1 against 39.2 ms, longest 142 against 72); SGLang with mixed steps matched vLLM's medians, and vLLM on FlashAttention 2 changed little, so the step rule decides, not the engine or the attention code. In a closed loop of 64 users requests come in waves: vLLM spreads each wave over about 16 mixed steps of about 128 ms, so first tokens come at 383 ms and an answer has about 12 pauses of about 128 ms; SGLang runs the wave as 9 prefill batches in a row, so first tokens come at 1,073 ms and most answers pause once, for the batches after their own (986 ms median, up to about 2 s), counted exactly by the pause rule. The p99 gap cannot see a single long pause among 255 gaps, so the longest gap must be reported beside it.
4. QUESTIONS:
   - "vLLM's also carries a next token for each of the about 28 decoding requests ..., so it ends later (the likely source of the 6.3 ms)": lesson 6's formula gives about 0.099 ms per decoding request, so 28 requests would add about 2.8 ms; where does the rest of the 6.3 ms come from?
   - "Tokens a second: 3,317 and 3,251" (intro) and the closed-loop table: why is throughput the same when the schedules are so different? The page shows it but never says why (same prefill arithmetic and same decode steps in total?).
   - "Here vLLM wins the first token and SGLang the smoothness after the pause": is a single 1 to 2 s pause after the first token actually better for a user than 12 pauses of 128 ms? The page says "ask which promise", but does not say which a chat user would prefer.
5. MISCONCEPTION: that SGLang streams more smoothly because its p99 gap is 12.9 ms (the Tempting line addresses it); a second one: that the closed-loop numbers describe real users, when lesson 5 said the waves are an artefact of the closed loop.
6. FOLLOW: 3.

## 7 Cache-aware routing

1. LOST AT: None as a stop in the main line; the four rules read clearly. The nearest snag: "Least work first. Candidates are ranked by this request's uncached tokens": "least work" suggests the replica's total work, but load is ignored except for exact ties (rule 3 says "however long its queue"), so the name misleads until rule 3.
2. UNEXPLAINED: "events the replicas send as they cache and evict tokens" (how current the router's tree is); "1,024 tokens" (why this gate); "power of two choices" (defined in rule 4, but not why two random replicas rather than the least loaded); "(its default policy is power of two choices, rule 4)".
3. EXPLAIN BACK: Each replica has its own cache, so a request reuses a prefix only if it lands on the replica that holds it; round robin sends a conversation's next turn to the wrong replica about half the time. SGLang's router keeps its own tree of each replica's cache, updated from the replicas' events, and each replica reports its queued prefill tokens as its load. With the cache-aware policy, only replicas holding at least 1,024 tokens of the prompt's start are candidates; the one with the fewest uncached tokens for this request wins, however busy, unless an admission limit (none by default) skips it; with no candidate, the less loaded of two random replicas gets it. So by default a real hit decides and load decides only without one; balanced affinity mode lets load win when the gap is large.
4. QUESTIONS:
   - "On the conversations trace a second turn of 433 tokens reuses 323 of them on the replica that served turn 1": this motivates routing with chat turns, but "the conversations trace's turns (320 to 954 tokens) would never be candidates". So what keeps a chat conversation on its replica with the default router? Is lowering the 1,024 gate the fix, and why is the default so high?
   - "the first replica to cache it is then the only candidate, so under the defaults every request goes there": why is a default that sends all traffic to one replica considered safe? Is balanced mode not the default for a reason?
   - "updated from events the replicas send": what if the router's tree is behind and the replica has already evicted the prefix?
5. MISCONCEPTION: that cache-aware routing with defaults keeps each chat conversation on its replica.
6. FOLLOW: 4.

## Summary for later

1. LOST AT: None.
2. UNEXPLAINED: "14.1 GB of bf16 weights" in What is still open, against section 1's "14.3 GiB" (same issue as above).
3. EXPLAIN BACK: SGLang and vLLM read the same weights per step and differ in decisions: a radix tree that reuses to the token but evicts whole nodes, against hash blocks that reuse whole blocks but evict one at a time; a queue that can be ordered by cache hits (lpm, dfs-weight), which matters on bursts of shared prefixes; prefill-first steps that give a sooner first token and long pauses, against mixed steps; and a router where a hit of 1,024 tokens decides. The table says which wins for which traffic; neither engine is faster overall.
4. QUESTIONS:
   - "256 users on one card: vLLM ... more cache room": could SGLang simply be given vLLM's cache room (a higher memory fraction or a smaller chunk), and would it then tie?
   - "A cache-aware router (not measured here)": since vLLM is the course's engine, does vLLM have a router that does the same?
5. MISCONCEPTION: that "the step rule decides, not the engine" means the two engines are interchangeable; the cache room, eviction grain and queue order still differ.
6. FOLLOW: 4.

## The three places most likely to make a newcomer give up

1. Section 6, the closed-loop paragraph and "The count, by hand": five servers, two loads and a dozen numbers in a row, and the mechanism that makes SGLang's waves stay packed while vLLM's spread is never stated, only measured; the reader must reconstruct why all 64 SGLang streams start decoding together before the count makes sense.
2. Section 4, from in-batch prefix caching to the 192-question run: the 32-token holding rule, the "next time" that conflicts with section 2's insert-at-finish, the 128 fallback and its 192 − 128 arithmetic, and dfs-weight having no fallback without a reason, all in a few paragraphs.
3. Section 1, how SGLang sizes its cache room: a fraction (0.772) whose origin is in an aside, applied to free memory rather than the card, ending as 0.743 of the card, with weights in GiB that do not match the course's 14.14 GB; and the consequence (fewer users fit) is not given until a closed aside in section 6.

## The single change that would help most

In section 6, before the closed-loop numbers, add one short step-by-step of one wave of 64 prompts on each engine (a stepper beside the text): on SGLang, all 64 prompts read in 9 prefill batches before any decode step, so every stream starts decoding in the same step, pauses for the batches after its own, and all end together, so the next wave arrives packed; on vLLM, the wave folded into 16 mixed steps of about 128 ms, each stream starting to decode as soon as its piece is read, so streams end at different steps and the next wave arrives spread. Close it with one sentence on why throughput is the same (the same prompt arithmetic and decode steps, only ordered differently). That turns the lesson's puzzle from a set of measured numbers into a mechanism the reader can predict. (Second-most useful: say in section 2 when a prompt's KV becomes findable in the tree, after its prefill or only when the request finishes, since section 4 depends on it.)
