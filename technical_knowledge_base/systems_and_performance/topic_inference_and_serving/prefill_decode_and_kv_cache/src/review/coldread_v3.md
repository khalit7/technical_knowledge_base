# Cold read, lesson 1 (v3): Prefill, decode and the KV cache

Reader: ML engineer, PyTorch daily, knows the transformer from zero; has read only the summaries of hardware lessons 0, 3, 4 and inference lesson 0.

---

## Opening ("Where we are", "What it took on trust", "This lesson's question", the first figure)

1. **LOST AT:** None in the main line. The question is well posed: 0.065 ms per prompt token against 9.73 ms per answer token, and 117 ms against 14.3 ms with and without "that store". Small snag in the figure caption: "the front end, network and queue (1.97 ms ...)": lesson 0's summary gave 1.96 ms for the front end; I can't tell if this is the same figure rounded differently or a different split.
2. **UNEXPLAINED:** "every canonical run of the course" (what makes a run canonical?); "world numbers.json, vllm.one.*" (source jargon, harmless); "FlashAttention 2" is only named here ("the attention code every canonical run of the course uses") and isn't defined until section 2; "the course's toy server ... section 1" (pointed forward, fine).
3. **EXPLAIN BACK:** On the desk (the 7B in bf16 under vLLM on one RTX 5090), the first token of lesson 0's request arrived after 35.1 ms and every later one 9.73 ms after the one before. Per token, the 512-token prefill cost 0.065 ms a token, 150 times less than an answer token. On a hand-written toy server, keeping a store between steps cut the step at 8,192 tokens from 117 ms to 14.3 ms. The lesson promises to explain why prompt tokens are cheap, what the model keeps between steps and what keeping it costs.
4. **QUESTIONS:**
   - "Lesson 0 left two things unexplained: why prefill handles 512 tokens for the price of a few". Lesson 0's summary already gave the step-cost rule and a crossing at "about 142 prompt tokens". So is this lesson re-deriving that, or adding something new?
   - "the token written after 8,192 others took 117 ms; with it, 14.3 ms": is that a different model and engine from the desk's? (Answered in section 2, but it is a natural worry here.)
5. **MISCONCEPTION:** "The first token is slow" could be read as "prefill is inefficient". In fact it is the most efficient pass per token, and the opening only resolves this through the per-token column.
6. **FOLLOW:** 5

---

## 1. Autoregressive generation: why would each token cost more the longer the text gets?

1. **LOST AT:** None that stops me. Small hesitation in the main line at the code comment "logits = model.forward(t, pos)  # [1, vocabulary]". From HF I expect logits of shape [batch, seq, vocab]. The toy apparently returns only the last position's scores, and I have to infer that from "only the scores computed at the last token are used". Does the toy still compute the output layer at every position and throw the rest away?
2. **UNEXPLAINED:** "Lesson 0's sketch of a generation loop (in its decode section) passed something called kv": lesson 0's summary has no such sketch, so I take it on trust. "the course world records the toy's step as overhead-bound" ("course world" is defined only as "the course's shared folder, world/toy/"). "pos" as an explicit argument to forward (why the model needs positions passed in is only said in section 2's closed aside on rotary embedding). The superlinear growth in the table (18.95 to 41.71 to 116.88 ms: doubling n nearly triples the time) is shown but its cause isn't given. In the "Sources" aside, "scaled-dot-product attention" is fine for me as a PyTorch user.
3. **EXPLAIN BACK:** A language model writes one token per forward pass. In the naive loop each pass runs the whole sequence so far through all layers and uses only the last position's scores to pick the next token, which is then appended. On the toy (the 0.5B in plain PyTorch) a step costs about 6.2 ms up to a few hundred tokens, because launching kernels from Python dominates (overhead-bound). Beyond that it grows with length, to 117 ms at 8,192 tokens. Counting positions, a P-token prompt and an N-token answer cost N×P + N(N−1)/2 positions instead of P + N − 1, so the work grows with the square of the answer's length: 213 times the necessary work for 512 + 256. That waste is mostly hidden on the toy by overhead (2.30 s against 1.60 s) but would not be on the desk's 7B.
4. **QUESTIONS:**
   - "Beyond that, the step grows with the length: 8,192 tokens take 117 ms": why faster than linearly? From 4,096 to 8,192 the step nearly triples. Is that attention's n² inside one pass (which only appears in section 3's aside)?
   - "Every step does again, for every earlier token, the work the step before already did": is all of it truly identical, including the last layers? (Section 2 answers this, but the reason isn't given here.)
   - "on the desk's 7B the same waste would cost about 10.4 s against 2.5 s": how is that estimated without running it? (Answered only in a section 3 aside.)
5. **MISCONCEPTION:** That a no-cache loop is "only 1.44 times slower", taken from the toy's 2.30 s against 1.60 s. The misconception box addresses this, but the toy's number is the only measured one in the section.
6. **FOLLOW:** 5

---

## 2. The KV cache: what does the model have to remember?

1. **LOST AT:** Main line, in the caption under the code: "Each layer of the 0.5B computes its keys and values in 2 groups, its key-value heads (its 14 query heads share them, 7 to each, a design section 5 explains)". The transformer from zero gave me multi-head attention with one key and value per head. "Key-value heads" fewer than query heads is new, and at this point I have to guess how 14 query heads "share" 2 key-value heads. The aside and section 5 explain it later. Second, smaller snag: "On the toy that is plain PyTorch attention with an explicit mask, slow for reasons this lesson did not measure". I don't know why an explicit mask would matter, and I'm left with an unexplained 14.3 ms.
2. **UNEXPLAINED:** "key-value heads", "query heads" (as different counts); "an explicit mask" (as opposed to what?); "tiles" in the FlashAttention sentence (roughly clear from hardware lesson 3's on-chip memory); "GrowingCache" internals beyond update (fine); "dim=2" (explained); "repeat_interleave" (aside only). "In bf16 the two loops can part after a few tokens" is explained in an aside. "Hugging Face's generate()" I know.
3. **EXPLAIN BACK:** Under the causal mask, everything a layer computes at position i depends only on tokens 0 to i, so earlier positions' keys and values never change when a token is appended. And only the newest position's output is used, so only it needs a query. So each attention layer keeps every token's key and value (the KV cache). The prefill runs the whole prompt once to fill it, and each decode step runs only the newest token, appends its key and value, and attends over everything kept. On the toy the step stays at about 6.2 ms up to 1,024 tokens instead of growing, and a 256-token answer takes 1.60 s instead of 2.30 s. The step still rises at long lengths (14.3 ms at 8,192) because attention works over every kept key and value. The result is identical in exact arithmetic; in bf16 rounding can flip near-tied choices.
4. **QUESTIONS:**
   - "Nothing else of the earlier positions is needed later: a layer's output at an earlier position mattered only as the next layer's input there": what about the residual stream and the last layer's output at earlier positions? I think the answer is "never needed", but the sentence makes me check.
   - "With the cache the step stays at the toy's fixed cost, about 6.2 ms, up to 1,024 tokens": at 64 tokens the cache saves nothing (6.25 against 6.24 ms). So is the cache pointless for short chats on a small model, or only on the toy?
   - "slow for reasons this lesson did not measure": the aside says attention takes 25 times its byte time. Would FlashAttention on the toy bring 14.3 ms back to about 6.2 ms?
5. **MISCONCEPTION:** That the KV cache stores the tokens, or the hidden states of earlier tokens (the box addresses this). A second one: that the cache makes long contexts free, because the table is flat to 1,024 tokens on the toy. That flatness is the overhead hiding the cost.
6. **FOLLOW:** 4

---

## 3. Prefill: why is a prompt token so cheap?

1. **LOST AT:** Main line: "(For a 128-token prompt that is 118, the value the hardware course's lesson 4 gives for the 7B; its "about 100" rounds that and the 0.5B's 94.)" I can't reconcile this with my summary: hardware lesson 4's summary says "about 100 for one 128-token prompt (the output layer serves only its last token; just under the ridge)" and names no model, and "the 0.5B's 94" comes from nowhere. Otherwise the section follows, given the step-cost rule from lesson 0.
2. **UNEXPLAINED:** "the engine's scheduler put it into a step" ("scheduler" isn't defined in my summaries; "engine step" is). "the counting rule of the hardware course's lesson 6, Performance math" (I haven't read lesson 6; the rule itself, 2 FLOPs per weight, I know from hardware lesson 0). "13.05 billion FLOPs" is derived only in the Sources aside (6,525,621,760 weights without the output layer). "the 0.5B's 94". "canonical run" again. Asides: "token budget", "chunked prefill" (pointed to lesson 3); "prefix caching on" in Sources.
3. **EXPLAIN BACK:** In a prefill every weight matrix multiplies a matrix with one row per prompt token, so each weight is read from memory once and used for every row. By the step-cost rule the pass takes about the longer of the weights' read (8.40 ms) and the arithmetic (n × 0.059 ms at 220.7 TFLOP/s), plus overhead. The two cross at about 142 tokens, which in roofline terms is where the intensity, 0.92 × n FLOPs per byte, reaches the ridge of 131. Below that a prefill costs about one read plus a few ms (10.2 ms for 1 token, 12.8 ms for 128); above it the time grows with the prompt and runs near the card's best rate (202 TFLOP/s at 512 tokens, about 210 from 1,024). Attention's own arithmetic grows with the square of the prompt and explains most of the gap at long prompts (11% of the arithmetic at 8,192).
4. **QUESTIONS:**
   - "A single-token prefill takes 1.8 ms more than the weights' read, a decode step 1.33 ms more (9.73 against 8.40), although both carry one token" (aside): why would a 1-token prefill be slower than a decode step? Does vLLM record CUDA graphs only for decode?
   - "Each weight travels from memory to the chip once and is then used for every row": does the prefill also pay to write 512 tokens' keys and values into the cache, and to move activations? Why are those bytes left out of the read?
   - "between 96 and 256 tokens it runs furthest ahead of the rule (14.6 ms at 160 tokens, where the rule says 9.5)": near the crossing the rule is 35% off. Is the max() a poor model there because read and arithmetic don't overlap perfectly?
5. **MISCONCEPTION:** That a prompt below about 142 tokens is "free" beyond one read, so you could pad prompts or append text at no cost. In fact the measured time still grows 25% from 1 to 128 tokens (10.2 to 12.8 ms), and the rule is least accurate exactly there.
6. **FOLLOW:** 4

---

## 4. Decode: why is an answer token so dear?

1. **LOST AT:** Main line, minor: "it leaves out attention's arithmetic over the cache: 4 × 28 × 3,584 FLOPs per cached token". The factor 4 isn't derived here: two multiply-adds per width element, one for comparing with the key and one for mixing the value? Section 3's aside gave "2 × width × n² per layer with the causal mask", and I have to reconcile the two myself (n²/2 positions in prefill against n in decode). It's not essential to the line, so not a hard stop.
2. **UNEXPLAINED:** "4 × 28 × 3,584" (the 4); "Context (prompt tokens)" as a table header, while the text defines context as prompt plus answer so far (during the 128 answer tokens the context grows by up to 128). "speculative decoding, lesson 10, guesses several tokens and checks them in one pass" is a forward pointer, fine. "the sampler" (in the 1.31 ms aside; lesson 2). "its start-up log" as evidence of CUDA graphs (fine).
3. **EXPLAIN BACK:** A decode step multiplies one token by every weight matrix: 14.14 GFLOP, 0.064 ms of arithmetic. But it must read all 14.14 GB of weights, 8.40 ms, so it is memory-bound (intensity about 1 FLOP per byte against a ridge of 131) and runs at 1.45 TFLOP/s, 0.66% of the card. It also reads the KV cache, 56 KiB per token of context. Measured on the desk, the step rises by about 0.034 ms per 1,000 context tokens, matching the extra read, so even at 32,000 tokens the cache is only 12% of the bytes for one user. The rule explains 8.42 of the 9.73 ms; the other 1.31 ms isn't launch overhead (vLLM uses CUDA graphs) and isn't split here. Doubling FLOPs would not speed up one user's decode; faster memory, fewer bytes or more tokens per read would.
4. **QUESTIONS:**
   - "the arithmetic is idle 99% of the time" (So far): if one read could serve many tokens, why doesn't the engine do that already for one user? (Points to batching in lesson 3 and speculative decoding in lesson 10, both only named.)
   - "at 16,384 tokens it is 0.75 against 0.55 ms (the aside)": the aside says "not explained here". Is this noise from 3 requests × 3 repeats, or something real (a different FlashAttention path at that length)?
   - "for one user on this model, decode is a read of the weights, plus a little": does that still hold with 64 users at 4,096 tokens each, where the caches together outweigh the weights? (Section 5's table suggests not, but the page doesn't connect the two.)
5. **MISCONCEPTION:** "The KV cache is a negligible cost." The section shows it's 12% at 32,000 tokens for one user, and the "plus a little" sentence invites generalising. Many users' caches are each read separately, and the page only implies this.
6. **FOLLOW:** 4

---

## 5. KV cache size: how much memory does remembering take?

1. **LOST AT:** None that stops me in the main line. The first real pause is "the engine preempts a running request, taking its blocks back to recompute it later (lesson 4)": "recompute it later" makes sense only once I realise that a request whose cache is dropped must be prefilled again. That's inferable, but the page doesn't say it.
2. **UNEXPLAINED:** "num_hidden_layers", "num_attention_heads", "num_key_value_heads" (shown with meanings; fine). "blocks, fixed pieces of 64 tokens' keys and values" (defined in passing; why 64?). "preempts", "evicted" (glossed). "Attention variants owns it ...; Long context owns the cache's growth" refers to knowledge base pages I don't have. "the count lesson 4, The KV cache as memory uses" (fine). Asides: "multi-head latent attention, MLA ... one compressed latent of 576 numbers"; "non-torch memory".
3. **EXPLAIN BACK:** One token's cache is layers × 2 (key and value) × KV heads × head size × bytes: 56 KiB for the 7B (28 × 2 × 4 × 128 × 2) and 12 KiB for the 0.5B, which the toy's tensors confirm. The 7B is small because of grouped-query attention: 4 key-value heads shared by 28 query heads, 7 times less than one per query head (392 KiB). On the desk vLLM takes 90% of the card at start-up: 14.28 GiB of weights, 1.31 GiB of other memory and 12.63 GiB of cache room, enough for 236,544 tokens, handed out in 64-token blocks as requests grow. 64 users at 4,096 tokens need 14.0 GiB and don't fit (57 do); without GQA only 8 would. So the cache, not the weights or the arithmetic, sets how many long conversations run at once. A chat's next turn resends the whole conversation, and prefix caching lets a later request reuse a finished one's blocks.
4. **QUESTIONS:**
   - "of a 28.22 GiB budget (90% of what it sees on the card, --gpu-memory-utilization 0.9)": why 90% and not all of it? What is the other 10% kept for?
   - "a request does not reserve its whole window up front, it takes blocks as it grows": then how does the engine know, when it admits a request, that it won't run out halfway through the answer? (Preemption is named; the admission policy isn't.)
   - "GQA is a choice made when the model is designed and trained, not a serving setting": does sharing key-value heads cost the model quality? Why not 1 key-value head?
5. **MISCONCEPTION:** That vLLM's 90% memory use (cache room taken at start-up) means the cache is full. The misconception box says the cache "already has 12.63 GiB, nearly as much as the weights", which reads as if it were occupied, when it's room reserved, mostly empty for one user.
6. **FOLLOW:** 4

---

## 6. Latency metrics: time to first token, time per output token, inter-token latency

1. **LOST AT:** Main line: "(a 132 ms gap is a step that also prefills other users' prompts: with 64 users, prompts and everyone's decode share steps, which lesson 3 owns and measures)". Lesson 0 taught static batching (a batch fixed until its longest request ends). A step that mixes one user's prefill with others' decode is new, and so is a decode step costing 12.1 ms at 64 users. I accept it on trust, but I can't see why one such step takes 132 ms (several 512-token prompts in one step? the 2,048-token budget from section 3's aside would make it about 120 ms). The section's main point (TPOT averages, ITL keeps pauses) still comes through.
2. **UNEXPLAINED:** "a step that also prefills other users' prompts" (mixed steps); "closed loop" (defined in lesson 0's terms, fine); "histograms" (as a metrics format, roughly known); "the API server" and "engine core" (glossed); "/metrics endpoint" (aside). "standard deviation", "e2el" (aside, fine). "MLPerf ... Server scenario", "conversational category", "interactive" (aside; only partly glossed).
3. **EXPLAIN BACK:** For a request sent at t_0 whose N tokens arrive at t_1 to t_N: TTFT = t_1 − t_0, E2E = t_N − t_0, TPOT = (E2E − TTFT) ÷ (N − 1), one value per request, and ITL is the list of every gap, pooled over all requests. So E2E = TTFT + (N − 1) × TPOT (2,516 ms on the desk). vLLM's own clock starts at the API server's arrival stamp, so its TTFT (34.26 ms) is a little under the client's (35.1 ms); alone, TTFT is a prefill plus about 2 ms and TPOT is a decode step. With one user TPOT and ITL agree. With 64 users they don't: TPOT averages long pauses away (p99 19.5 ms) while ITL keeps them in its tail (p99 132 ms). So a latency promise has to name the metric and the statistic.
4. **QUESTIONS:**
   - "A user reading along feels the pauses": if ITL's tail is what users feel, why do benchmarks such as MLPerf (aside) set their limit on TPOT? Which should a service promise?
   - "With 64 users on the desk ... TPOT's median was 18.3 ms": the step-cost rule says one read serves many users. Why is the median gap 12.1 ms, not about 9.7?
   - "If a streamed chunk carries several tokens, vLLM's benchmark counts one gap per chunk": when does a chunk carry several tokens, and does that make ITL look worse than it is?
5. **MISCONCEPTION:** That a low mean or median TPOT means a smooth stream. The page argues against it, but a newcomer reading only the numbers may take TPOT as the "per-token latency" that users feel.
6. **FOLLOW:** 3

---

## Summary for later

1. **LOST AT:** None; it restates the lesson. One phrase reads oddly: "8.40 ms plus 0.034 ms per 1,000 tokens of cache, plus about 1.3 ms". The 1.3 ms is called "not split" in section 4, but here it reads as a fixed constant at any context, and at 16,384 tokens it wasn't.
2. **UNEXPLAINED:** "multi-head latent attention (MLA)" in the term list: it appeared only in a closed aside, so a reader who skipped the asides meets it here as a term "this lesson defined".
3. **EXPLAIN BACK:** Generation is one pass per token. The KV cache keeps every layer's keys and values so each step runs only the newest token, with the same answer. Prefill shares one read of the weights among all prompt tokens and is compute-bound past about 142 tokens. Decode reads all weights for one token per user and is memory-bound, with the cache adding to the read. The cache costs layers × 2 × KV heads × head size × bytes per token, so it caps how many users fit. TTFT, TPOT and ITL measure different things, and a promise must say which one.
4. **QUESTIONS:**
   - "lesson 3 then puts many users into one step ... until the arithmetic or the cache room runs out": on the desk, which runs out first for typical chats? Section 5 suggests the cache at 4,096 tokens, while lesson 0's summary named the engine's 256-request cap.
   - "Overhead ... a small model, little work per pass": does a large model on vLLM ever become overhead-bound, or do CUDA graphs end that?
5. **MISCONCEPTION:** That the 142-token crossing is a property of the model alone. It depends on the card (the H200 aside gives about 223), and that is stated only in an aside.
6. **FOLLOW:** 5

---

## The three places most likely to make a newcomer give up

1. **Section 6, the 64-user paragraph.** It relies on steps that mix prefill and decode, which haven't been taught, and its numbers (12.1 ms median gap, 132 ms pauses, 18.3 ms TPOT) can't be checked against anything the page has built. It comes at the end, when the reader is most tired.
2. **Section 2's caption under the code and its long-context rise.** Key-value heads fewer than query heads appear in a code caption three sections before GQA is defined. And the toy's 14.3 ms at 8,192 tokens is left "slow for reasons this lesson did not measure", so the first long-context number the reader meets is officially unexplained.
3. **Section 3's roofline paragraph and the density of reconciling numbers.** The "118 ... about 100 ... the 0.5B's 94" parenthesis contradicts what the reader remembers from hardware lesson 4. With 32.8 against 33.1 ms, 13.05 against 14.14 GFLOP and 131 against 142, the section asks the reader to reconcile five near-duplicate numbers in one screen.

## The single change that would help most

In section 6, put one plain sentence ahead of the 64-user comparison: "with many users, the engine adds new users' prompts into the same steps as everyone's decode, so a step that carries a prompt's prefill takes as long as that prefill (section 3's table: tens to over a hundred ms), and every user in that step waits for it." Then the 132 ms pause follows from section 3's own numbers instead of a forward reference, and the TPOT against ITL lesson lands. (Close second: in section 2's code caption, replace "2 groups, its key-value heads (...)" with "2 key-value heads (each shared by 7 of the 14 query heads; section 5)" and drop the "explicit mask" clause from the main line.)
