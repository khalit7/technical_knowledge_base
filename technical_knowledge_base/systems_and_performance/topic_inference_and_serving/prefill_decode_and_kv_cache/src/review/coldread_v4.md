# Cold read, lesson 1 (text_v4)

Reader: an ML engineer who knows training, PyTorch and the decoder-only transformer, plus exactly the summaries of hardware lessons 0, 3, 4 and inference lesson 0. I checked the arithmetic as I went. Every number I recomputed matches the page; the few small inconsistencies I found are listed where they occur.

---

## Opening: Where we are, the question, core ideas, "You need", first figure

1. LOST AT: None in the main line. One small snag: "Every decode step reads, from the card's memory, the 14.14 GB of weights the model multiplies by". A reader who computes 7.6 billion × 2 bytes = 15.2 GB will wonder where the other 1 GB went. "the model multiplies by" hints at the answer, but the explicit reason (the 1.09 GB input table is only looked up) appears only in a closed aside in section 5.
2. UNEXPLAINED: "the attention code every canonical run of the course uses" (what a "canonical run" is: section 3 later calls it "the course world's reference measurement", but not here); "world numbers.json, vllm.one.*" (a source key, before "the course world" has been defined); "FlashAttention 2" (named here, defined only in section 2).
3. EXPLAIN BACK: Lesson 0 served one 512-token prompt with a 256-token answer on the desk (the 7B in bf16, vLLM, one RTX 5090). Prefill made the first token and 255 decode steps made the rest, each step reading 14.14 GB of weights, so no step can take less than 8.40 ms. Per token, the prompt cost 0.065 ms and each answer token 9.73 ms, 150 times more. On a hand-written toy server, the token after 8,192 others took 117 ms without a stored cache and 14.3 ms with one. The lesson asks why prompt tokens are cheap, what is kept between steps, and what keeping it costs.
4. QUESTIONS:
   - "A prompt token is 150 times cheaper than an answer token, on the same model and the same card." Is it the same work per token (same FLOPs) and only the timing differs, or is the work itself different? (Section 3 answers this.)
   - "the 14.14 GB of weights the model multiplies by": why is this not 7.6 billion × 2 bytes = 15.2 GB?
5. MISCONCEPTION: that the 150x gap comes from different amounts of arithmetic per token, rather than from how one weight read is shared.
6. FOLLOW: 5

---

## 1. Autoregressive generation

1. LOST AT: Main line: "Lesson 0's sketch of a generation loop (in its decode section) passed something called kv from step to step to avoid that". My lesson 0 summary has no such sketch, so I cannot picture what is meant. It is harmless, because the next section explains the idea. A second, smaller stop: "Beyond that, the step grows with the length". Between 512 and 4,096 tokens the page does not say why the step grows (I would guess the weights' arithmetic over n rows, by the step-cost rule). Only the growth from 4,096 to 8,192 gets a reason (attention's square).
2. UNEXPLAINED: "lesson 0's sketch ... passed something called kv"; "pos" in the code (why the model needs positions passed in; rotary embeddings are explained only in a section 2 aside); "logits ... [1, vocabulary]" (the shape suggests the toy computes scores only at the last position, while the text says "only the scores computed at the last token are used", which suggests they are computed everywhere; which is it?); "the course world" (defined in a parenthesis nested inside another parenthesis); in the DeepSeek aside, "DeepSeek-V3 can predict more than one token per pass" (aside only).
3. EXPLAIN BACK: A language model writes one token per forward pass. Each pass runs over all the tokens so far and uses only the last position's scores. The toy server's simplest loop feeds the whole, growing sequence back through all 24 layers every step. That costs about 6.2 ms per step while the 0.5B is overhead-bound, then grows to 117 ms at 8,192 tokens. Counting positions, an answer of N tokens after a P-token prompt processes N × P + N(N − 1) ÷ 2 positions instead of P + N − 1: 213 times the work for 512 + 256.
4. QUESTIONS:
   - "Beyond that, the step grows with the length". At 512 to 4,096 tokens, is the growth the weights' arithmetic over n rows (prefill-like) or attention? Only the top end gets a reason.
   - "the 213 times the work cost only 1.44 times the time": if the waste is hidden by overhead on the toy, does the toy fairly show the problem at all? (The 10.4 s versus 2.5 s figure for the desk answers this, but by a forward reference.)
   - "only the scores computed at the last token are used": does the model still compute the output layer at every position? (Section 3 implies that it does not in prefill; for the toy it is unclear.)
5. MISCONCEPTION: that the toy's growth from 6.2 to 117 ms is all attention's square; the page says that only for the last doubling.
6. FOLLOW: 4

---

## 2. The KV cache

1. LOST AT: Main line, the caption under the code: "Each layer of the 0.5B computes its keys and values in 2 groups, its key-value heads, each shared by 7 of its 14 query heads (grouped-query attention, section 5)". Grouped-query attention is new to me and is compressed into one clause here, attached to a tensor-shape explanation. I can read past it, but I have to guess how one key can serve several query heads until section 5 (or the closed aside) says it plainly.
2. UNEXPLAINED: "key-value heads", "query heads", "grouped-query attention" (forward-referenced to section 5); "head size" (glossed as "a vector of 64 numbers", fine); "repeat_interleave" (aside only); "CUDA events" (aside only); "tiles" and "fused attention kernel" (I know fusion from hardware lesson 0, so this is acceptable); "prefix caching" (aside, pointed to lesson 4).
3. EXPLAIN BACK: Because of the causal mask, everything a layer computes at position i depends only on tokens 0 to i, so earlier positions' keys and values never change. Only the newest position needs a query, since only its scores pick the next token. So each layer keeps its keys and values (the KV cache), the prompt is run once (the prefill), and each later step runs only the newest token, appending its key and value and attending over everything kept. On the toy the step then stays at about 6.2 ms up to 1,024 tokens and 14.3 ms at 8,192, and the whole answer takes 1.60 s instead of 2.30 s. The answer is the same in exact arithmetic; in bf16 the two loops can part because of rounding order.
4. QUESTIONS:
   - "k, v = torch.cat([self.k[i], k], dim=2), ..." copies the whole cache every step, so the copy grows with the conversation. Is this what real engines do? (The aside times it at 0.16 ms; section 5 mentions blocks; but the main line does not say whether this is the toy's shortcut.)
   - "On the toy that is plain PyTorch attention, slow for reasons this lesson did not measure": why would plain attention be 25 times slower than reading its inputs? Is it the explicit mask?
   - "In bf16 the two loops can part after a few tokens": does that mean an engine with a cache gives different answers from the same model run another way, and does that matter in production? (Pointed to lesson 2.)
5. MISCONCEPTION: that the cache keeps every layer's whole output (hidden states) for every token. The page says "Nothing else of the earlier positions is needed later", but a reader skimming may still think that.
6. FOLLOW: 4

---

## 3. Prefill: compute-bound

1. LOST AT: Main line: "read vLLM's own record of each request's prefill time (from the moment the engine's scheduler put it into a step to its first token)". "Scheduler" is not in my lesson 0 summary and is defined only in section 6. A second stop is the roofline paragraph's parenthesis: "(For a 128-token prompt that is 118 for the 7B; the same count gives 94 for the 0.5B, and the hardware course's lesson 4 quotes 'about 100' for such a prompt.)" My hardware lesson 4 summary says "about 100 for one 128-token prompt" without naming the model, so I cannot tell which of 118 and 94 it corresponds to, or whether something is wrong.
2. UNEXPLAINED: "the engine's scheduler" (defined in section 6); "lesson 6, Performance math" of the hardware course (not in my summaries, though hardware lesson 0's "FLOPs ≈ 2 × weights per token" covers the counting rule); "canonical run" (glossed in a parenthesis); "token budget", "chunked prefill" (aside only). Number switch: the table gives 32.8 ms at 512 tokens, but the formula line and "How much the rule explains" use 33.1 ms ("30.3 of 33.1 ms at 512"). The page explains the two runs once, but a reader comparing the rule with the table on the same line sees two different "measured" values.
3. EXPLAIN BACK: In a prefill every weight matrix multiplies one row per prompt token, so each weight is read once and used for every row. By the step-cost rule the pass takes about the longer of the 8.40 ms read and n × 0.059 ms of arithmetic (13.05 GFLOP per prompt token at 220.7 TFLOP/s). The two cross at about 142 tokens, which is where the pass's arithmetic intensity, 0.92 × n FLOPs per byte, reaches the ridge of 131. Below that a prompt costs about one read (10.2 ms for 1 token, 12.8 ms for 128). Above it the time grows with the tokens, and 512 tokens run at 202 TFLOP/s, 91% of the card's best; attention's square adds about 11% of the arithmetic at 8,192 tokens.
4. QUESTIONS:
   - "Each weight travels from memory to the chip once and is then used for every row." Most weight matrices are larger than the 96 MiB L2 (hardware lesson 3). How does the GPU reuse a weight for all rows without fetching it again? Is the real traffic the "least DRAM traffic" that hardware lesson 4 counts?
   - "A single token costs 10.2 ms" while a decode step, also one token, costs 9.73 ms. Why is a 1-token prefill slower than a decode step? (The aside says "not split".)
   - "vLLM 0.35 puts at most 2,048 tokens into one engine step" (aside): if long prompts are prefilled in pieces, the weights are read once per piece. Does the "one read shared by all tokens" picture still hold, and does it matter? (By the rule's numbers it does not, but the page does not say so.)
5. MISCONCEPTION: that a prompt token is cheap because it skips work. In fact it does almost the same arithmetic as an answer token (13.05 against 14.14 GFLOP); it is cheap only because the weights' read is shared among many tokens.
6. FOLLOW: 4

---

## 4. Decode: memory-bound

1. LOST AT: None in the main line. The densest sentence, which needs a second reading, is the parenthesis inside a parenthesis inside a parenthesis in "(it leaves out attention's arithmetic over the cache: 4 × 28 × 3,584 FLOPs per cached token (in each of 28 layers ... (… 2 FLOPs each) ...)". Also, the key-value cache's 56 KiB per token is used here before section 5 derives it (this is said openly).
2. UNEXPLAINED: "56 KiB" (forward reference, stated); "the sampler" (aside only); "speculative decoding" (named and glossed in a clause, fine); "context window" (glossed); "tensor cores" (aside, glossed). Rounding drift: the formula gives 8.41 ms and "the remaining 1.31 ms", while the aside says "the rule's 8.42 ms" and "1.31 ms above". 9.73 − 8.41 = 1.32, so the two lines do not quite reconcile. This is minor, but a careful reader checks it.
3. EXPLAIN BACK: A decode step multiplies one new token by every weight matrix. That is 14.14 GFLOP, 0.064 ms of arithmetic, but it needs all 14.14 GB of weights read from memory, 8.40 ms. So the step is memory-bound: 9.73 ms measured, 1.45 TFLOP/s, 0.66% of the card's arithmetic, an intensity of about 1 FLOP per byte against a ridge of 131. The cache is read too, 56 KiB per token of context, adding about 0.034 ms per 1,000 tokens. The measured rise up to 32,000 tokens matches that within 0.03 ms everywhere except 16,384. For one user, the speed limit is bandwidth ÷ bytes per token, about 119 tokens a second on the bench.
4. QUESTIONS:
   - "the remaining 1.31 ms is not kernel launching one by one from Python; this lesson did not split it further": what is it, then? It is 13% of every answer token.
   - "What speeds up decode for one user is a faster memory or fewer bytes per step": why can the weights not stay in the L2 between steps? (Inferrable from hardware lesson 3: 14 GB against 96 MiB. The page does not say it here.)
   - "for one user on this model, decode is a read of the weights, plus a little": with many users, does the cache become the bigger read? (Raised by the 246,600-token figure, which applies to one user; with 64 users the caches add up. Section 5 and lesson 3 hint at this.)
5. MISCONCEPTION: that a faster GPU (more TFLOP/s) speeds up chat answers. The page addresses this directly. The one I expect after reading is subtler: that a longer conversation makes decode noticeably slower for one user; it adds only 1.1 ms at 32,000 tokens.
6. FOLLOW: 5

---

## 5. KV cache size

1. LOST AT: Main line: "of a 28.22 GiB budget (90% of what it sees on the card, --gpu-memory-utilization 0.9)". Why only 90%, and what happens to the other 10%? This is not said; it is only a small stop. A second snag is units: the page has used 14.14 GB for the weights throughout, and here they are "14.28 GiB". A reader can take these as two different amounts (one in GB, one in GiB, and the GiB figure includes the input table) until the closed aside reconciles them. The note "(Engines report memory in KiB, MiB and GiB ...)" helps, but it does not say that 14.28 GiB is more weights than the 14.14 GB.
2. UNEXPLAINED: "blocks, fixed pieces of 64 tokens' keys and values" (glossed and forward-referenced to lesson 4, fine); "preempts" (glossed); "prefix caching ... evicted" (glossed); "Attention variants owns it ... Long context owns the cache's growth" (pages I have not read; fine as pointers); "--gpu-memory-utilization 0.9" (the reason for 0.9 is not given); "working memory and the like" (itemised in the aside).
3. EXPLAIN BACK: One token's cache is layers × 2 × KV heads × head size × bytes. That is 57,344 B (56 KiB) for the 7B and 12,288 B for the 0.5B, which the toy confirms from its tensors. The 7B's cache is small because of grouped-query attention: 4 key-value heads shared by 28 query heads; one per query head would be 7 times larger, 392 KiB. At start-up vLLM sets aside 12.63 GiB of cache room on the desk, 236,544 tokens, handed out in 64-token blocks as requests grow. So 64 users at 4,096 tokens do not fit (only 57 do), while 300 users at 768 tokens do. The cache, not the weights, limits how many long conversations run at once.
4. QUESTIONS:
   - "a 28.22 GiB budget (90% of what it sees on the card ...)": why 90%, and what if I set it to 1.0?
   - "the next turn of a chat sends the whole conversation again": why does the server not simply keep each conversation's cache until the next turn? Prefix caching does this only while room lasts; what decides eviction? (Pointed to lesson 4.)
   - "7.22 requests at full length would fill the room; a request does not reserve its whole window up front": then what happens when several requests grow at once and the room runs out mid-answer? (Preemption is mentioned in the table, but the main line does not say how often it happens or what it costs.)
5. MISCONCEPTION: that GQA is a serving optimisation you can switch on. The page says it is a design choice, but it sits beside many engine settings. Another likely one: that "236,544 tokens" means 236,544 per user rather than for all users together.
6. FOLLOW: 4

---

## 6. Latency metrics: TTFT, TPOT, ITL

1. LOST AT: Main line, in "Why both TPOT and ITL": "section 3's table gives its size: 128.0 ms for 2,048 prompt tokens, the most one step takes on this card". Why is a 2,048-token prefill "the most one step takes"? The reason (vLLM's 2,048-token budget per step, with longer prompts prefilled in pieces) is only in a closed aside of section 3. A reader who skipped that aside cannot follow "the most one step takes" or "a full 2,048-token piece of someone's prompt". Related: I do not know what prompts the 64 users sent. If they were lesson 0's 512-token prompts, a 2,048-token step would hold pieces of four prompts, not "a piece of someone's prompt". The page does not say.
2. UNEXPLAINED: "the harness" (named in section 1's nested parenthesis, never said to be the benchmark client); "a closed loop" (sources only; in my lesson 0 summary, fine); "11.24 ms in lesson 3" (a number from a lesson I have not read). This also seems to clash with my lesson 0 summary's "64 equal requests in 2.5 times the time of one" and with hardware lesson 0's "64 sequences cost 17% more time per step". 11.24 ÷ 9.73 is about 1.16, which matches the 17% but not the 2.5 times. I suspect the 2.5 counts whole requests with their prefills, but the page does not reconcile them. Also unexplained: "chunk" (glossed); the vLLM histogram names (fine as names); "p99" (defined in my lesson 0 summary and glossed again here).
3. EXPLAIN BACK: TTFT is the time from sending a request to its first token; TPOT is one request's time after its first token divided by its remaining tokens; ITL is every single gap, pooled over all requests; and E2E = TTFT + (N − 1) × TPOT (35.1 + 255 × 9.73 = 2,516 ms on the desk). vLLM's own TTFT starts at the API server's arrival stamp. On the desk alone it is 34.26 ms, almost all prefill, and the client sees 0.84 ms more. TPOT and ITL agree for one user. With 64 users, a step that also carries a prefill makes everyone in it wait, so ITL's p99 reached 132 ms while TPOT's p99 was 19.5 ms: TPOT spreads the pauses over a request's tokens, while ITL keeps each one.
4. QUESTIONS:
   - "puts a newly arrived prompt's prefill into the same step as everyone's decode": why would the engine do that if it stalls 64 users? What is the alternative and its cost? (Pointed to lesson 3.)
   - "a 132 ms gap matches a step that also carries a full 2,048-token piece of someone's prompt": what prompts did the 64 users send, and how often does such a step occur?
   - "A user reading along feels the pauses": so which metric should a latency promise use, TPOT or ITL percentiles? The MLPerf aside uses p99 TPOT. Does that hide exactly the pauses this section warns about?
5. MISCONCEPTION: that TPOT is the time of one decode step. Alone it is, but at 64 users the median TPOT (18.3 ms) is well above the median step gap (12.1 ms). Also: that TTFT measured by vLLM equals TTFT seen by the user (it starts later, at the arrival stamp).
6. FOLLOW: 3 (the 64-user paragraph is the hardest of the lesson: it relies on an aside of section 3, on lesson 3's number, and on an unstated workload)

---

## Summary for later

1. LOST AT: None. Everything here was taught above.
2. UNEXPLAINED: "plus about 1.3 ms at short contexts" (the page admits it is not split); the terms list includes "matmul" and "kernel", both glossed earlier.
3. EXPLAIN BACK: A generation loop with a cache runs the prompt once and then one token per step, reading the kept keys and values. Prefill is about max(8.40 ms, n × 0.059 ms) plus overhead, plus attention's square beyond about 2,000 tokens. Decode is about 8.40 ms plus 0.034 ms per 1,000 tokens of cache plus about 1.3 ms. Cache per token is layers × 2 × KV heads × head size × bytes, and room ÷ that is how many tokens fit. TTFT, TPOT and ITL measure the first wait, a request's average gap and every gap.
4. QUESTIONS:
   - "lesson 3 then puts many users into one step, so that one read of the weights serves them all, until the arithmetic or the cache room runs out": which runs out first on the desk for typical chat lengths? Section 5 suggests the cache; the step-cost rule suggests about 131 tokens per step.
5. MISCONCEPTION: that the three limits (overhead, memory, arithmetic) belong to different models rather than to different amounts of work per pass. The table pairs each with a model and a phase, so it can read that way.
6. FOLLOW: 5

---

## Where a newcomer is most likely to give up

1. Section 6, "Why both TPOT and ITL". It depends on the 2,048-token step budget, which is only in a closed aside of section 3, and on lesson 3's 11.24 ms. It also leaves the 64 users' workload unstated, and its explanation of why median TPOT sits above median ITL is compressed into one sentence.
2. Section 3, the roofline paragraph and "How much the rule explains". It has nested parentheticals (118 for the 7B, 94 for the 0.5B, "about 100" from a lesson whose summary does not name the model). It switches between 32.8 and 33.1 ms for the same 512-token prefill, and the scheduler is used before it is defined.
3. Section 2's code and its caption, which introduce key-value heads and grouped-query attention, a four-dimensional shape and dim=2 in one dense caption three sections before GQA is taught. Close behind: section 4's three-deep parenthesis on attention's FLOPs over the cache.

## The single change that would help most

Move the step budget into the main line once, where section 6 first needs it: "vLLM puts at most 2,048 tokens into one engine step, so a longer prompt is prefilled in 2,048-token pieces over several steps; a step carrying a full piece takes about 128 ms". In the same paragraph, say what prompts the 64 users sent. This removes the one place where the main line depends on a closed aside, and makes the 132 ms p99 follow from what the page has already taught.
