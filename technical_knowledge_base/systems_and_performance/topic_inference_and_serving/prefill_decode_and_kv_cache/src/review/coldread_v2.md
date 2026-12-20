# Cold read, lesson 1 (text_v2): Prefill, decode and the KV cache

Reader: ML engineer, knows only the summaries hw0, hw3, hw4, inf0. I checked the page's arithmetic as I went. Almost every number I recomputed agrees. The few that do not are listed where they occur.

---

## Where we are (intro, core-ideas list, "You need", opening figure)

1. **LOST AT:** None. The opening question works: 0.065 ms against 9.73 ms a token, and 117 ms against 14.3 ms on the toy. Main line.
2. **UNEXPLAINED:**
   - "FlashAttention 2 (the attention code every canonical run of the course uses)" (opening figure caption). It is named but never said what it does differently. This matters later: see section 2.
   - "canonical run".
   - "world numbers.json, vllm.one.*" (a source tag, harmless).
   - "ITL" in the core-ideas list. It is only a list, so this is acceptable.
   - "attention's own arithmetic beyond" in "What you will be able to do". It is explained only in section 3.
3. **EXPLAIN BACK:** Lesson 0 served one 512-token prompt with a 256-token answer on the desk (the 7B in bf16, vLLM, one RTX 5090). Prefill made the first token in 33.1 ms; each later token took a 9.73 ms decode step, against a memory floor of 8.40 ms. Per token, a prompt token costs about 150 times less than an answer token. Without "the store" (the KV cache), the toy's step at 8,192 tokens takes 117 ms instead of 14.3 ms. The lesson asks why, what is kept, and what keeping it costs.
4. **QUESTIONS:**
   - "Prefill took 33.1 ms for 512 prompt tokens, 0.065 ms a token; each answer token took 9.73 ms, 150 times more." Is the comparison fair? A prompt token produces no output, while an answer token is a whole pass. Am I comparing like with like?
   - "vLLM 0.35.0 with FlashAttention 2 (the attention code every canonical run of the course uses)". Does the choice of attention code change any of the numbers I am about to learn?
5. **MISCONCEPTION:** That "150 times cheaper" is a fixed property of prompt tokens, true at any prompt length. Section 3 shows that a 1-token prompt costs about as much as a decode step.
6. **FOLLOW:** 5

---

## 1. Autoregressive generation

1. **LOST AT:** None in the main line. A small snag: "Lesson 0's sketch of a generation loop passed something called kv from step to step". My lesson-0 summary has no such sketch, only "KV cache: the keys and values it keeps for later steps". I can guess what is meant, so I do not stop.
2. **UNEXPLAINED:**
   - "pos" in the code (the positions passed to forward). Its meaning is given after the code, so this is fine.
   - "revision 7ae5576", "safetensors", "seed 101" (sources aside only).
   - "DeepSeek-V3 can predict more than one token per pass" (aside; what does that mean?).
4. **QUESTIONS:**
   - "Beyond that, the step grows with the length: 8,192 tokens take 117 ms for one new token." What limits the no-cache step at long lengths: the weights' arithmetic over 8,192 rows, attention's square term, or something else? Section 3 later gives a prefill rule. Does that rule apply to the 0.5B here? The page never says.
   - "(On the toy at these lengths the 213 times the work cost only 1.44 times the time ...)". So for the toy at these lengths, does the cache hardly matter? Where is the crossover beyond which it pays off big?
   - "the 608 billion prompt tokens shared far fewer passes, many tokens to each" (aside). How many tokens go into one pass in a real service? Is that what batching (lesson 3) is about?
5. **MISCONCEPTION:** That 213 times the work means 213 times the time. The page warns against this, but only with the toy's overhead-bound numbers. A reader may then conclude the opposite: "recomputation is cheap in practice".
6. **FOLLOW:** 5

---

## 2. The KV cache

1. **LOST AT:** Main line, the long-context paragraph: "That is about 25 times what reading those keys and values (repeated, about 0.7 GB) takes at 1,684 GB/s, so it is not the bytes; which part of PyTorch's attention with the toy's explicit mask takes the time was not measured."
   - Up to here I was building the picture "a cached step = run one token + read the cache". Now attention over the cache is 25 times slower than its read, and no reason is given.
   - The next sentence adds an overlap effect that is also "not measured", and "explicit mask" is never explained.
   - I cannot tell whether this is a toy artefact or something that also happens on the desk. The next paragraph names "FlashAttention" as a difference, but does not say that this is what fixes it.
   - Section 4 later says decode is a memory read. This paragraph seems to contradict that, until I reach section 4's context sweep.
2. **UNEXPLAINED:**
   - "the toy's explicit mask" (explicit as opposed to what?).
   - "GPU time" against step time. It is implied that the GPU runs asynchronously from Python, but this is never said.
   - "Hugging Face's with a fixed-size cache" (fixed-size as opposed to growing: what difference does it make?).
   - "FlashAttention", again: only a name.
   - "repeat_interleave" (aside, explained in words, so fine).
   - "rotary embedding" (aside, explained, fine).
3. **EXPLAIN BACK:** In each attention layer, a token's keys and values depend only on the tokens up to it (causal mask), so they never change once computed. Only the newest token's output is used. Each layer therefore keeps every earlier token's key and value (the KV cache), and a step runs only the newest token: computing its query, key and value, appending its key and value, and attending over everything kept. On the toy the step then stays near its 6.2 ms fixed cost up to 1,024 tokens and reaches only 14.3 ms at 8,192, instead of 117 ms. The answer is the same in exact arithmetic, and can differ in bf16 only through rounding.
4. **QUESTIONS:**
   - "Only the newest position's output is used: its scores pick the next token. So only the newest position needs a query." That is true at the last layer. But in layer 3, the earlier positions' layer-2 outputs feed their layer-3 keys and values. Is the point that those are cached too, so earlier positions' hidden states are never needed? I had to work this out. The main line could say it in one clause. Section 5's aside says "nothing else of theirs", but that comes much later.
   - "the toy's 24 attention layers took 10.6 ms of GPU time at 8,192 tokens ... about 25 times what reading those keys and values ... takes". Why is attention over the cache so slow on the toy? Does the desk's FlashAttention avoid it, and is that what FlashAttention is for?
   - "torch.cat([self.k[i], k], dim=2)". This copies the whole cache every step. Is a growing cache like this what real engines do? The page hints at a fixed-size cache (HF) and blocks (lesson 4) but does not say why.
5. **MISCONCEPTION:** That with a cache the step's cost is independent of the length, because the toy's table is flat at 6.2 ms up to 1,024. That flatness is the toy's fixed overhead hiding the growth, which the page states only in the dense paragraph.
6. **FOLLOW:** 3. The main idea is clear (4), but the long-context paragraph is a wall of unmeasured caveats in the main line.

---

## 3. Prefill

1. **LOST AT:** Main line, the roofline paragraph: "(For a 128-token prompt that is 118; the hardware course's lesson 4 rounds the same count to about 100.)" My hw4 summary says "about 100 for one 128-token prompt". 118 is not "rounded" to 100. Is it the same count or a different one, counting different bytes? I stop to reconcile and cannot. A smaller hitch: the table's "Step-cost rule" column (8.4, 15.1, 30.3 ...) leaves out the "+ overhead" that the formula below it includes. Is the column the rule, or the rule without overhead?
2. **UNEXPLAINED:**
   - "from the moment the engine scheduled it" ("scheduled" is not defined. Is it when the request leaves the queue?).
   - "the counting rule of the hardware course's lesson 6, Performance math". I have not read hw lesson 6, though hw0's "2 × weights per token" covers the rule.
   - "matmul" (defined in passing, fine).
   - "token budget", "engine step ... in pieces of 2,048" (aside, pointer to lesson 3).
   - "chunked prefill", "--generation-config vllm", "request_prefill_time histogram" (sources aside).
3. **EXPLAIN BACK:** Prefill runs every prompt token through the model in one pass. Each weight is read once and used for every prompt token's row, so the pass costs the longer of one weights read (8.40 ms) and n × 0.059 ms of arithmetic, plus overhead. The two cross at about 142 tokens, where the arithmetic intensity (0.92 × n FLOPs per byte) reaches the card's ridge of 131. Below that, a prompt costs about one read (10.2 ms for 1 token, 12.8 ms for 128); above it, time grows in step with n, at about 202 to 210 TFLOP/s, close to the card's best. Beyond about 2,000 tokens, attention's own arithmetic, which grows with n², adds up to about 11%.
4. **QUESTIONS:**
   - "below it the pass still grows by 2.5 ms from 1 to 128 tokens while the read stays 8.40 ms." If arithmetic is "hidden under the read" below 142 tokens, why does time grow at all? Is the max() rule's sharp corner an idealisation?
   - "A single-token prefill takes 1.8 ms more than the read, against 1.33 ms for a decode step". Why is a 1-token prefill slower than a decode step, when both run one token? (Left unsplit; it nags.) Section 4 then gives the decode remainder as 1.31 ms. Two numbers for what looks like the same thing.
   - "so a prompt longer than that is prefilled in pieces of 2,048 over several steps" (aside). Does each piece re-read the weights, so the 8,192 prompt pays 4 reads? Is that why the rule under-predicts?
5. **MISCONCEPTION:** "A prompt token always costs 0.065 ms", so a short prompt is nearly free. In fact a 1-token prompt costs 10.2 ms, about one weights read.
6. **FOLLOW:** 4

---

## 4. Decode

1. **LOST AT:** None in the main line. One sentence makes me reread: "Each step also reads the KV cache: 56 KiB for every token of the context, the tokens in the cache (the prompt plus the answer so far) (57,344 bytes; a KiB is 1,024 bytes ...)". Two parentheticals stack on a definition of "context" squeezed into an appositive.
2. **UNEXPLAINED:**
   - "56 KiB": used before it is derived. The page says "section 5 derives the 56", so this is acceptable.
   - Why the cache read is counted but attention's arithmetic over the cache is not, in the decode rule.
   - "speculative decoding ... guesses several tokens and checks them in one pass" (a pointer only, fine).
   - "GDDR7" (aside; known from hw3 as GDDR).
3. **EXPLAIN BACK:** A decode step runs one token, so each 2-byte weight is used for just 2 FLOPs, an intensity of about 1 against the ridge of 131. The step is memory-bound: reading 14.14 GB takes 8.40 ms of the 9.73 ms, while the arithmetic would take 0.064 ms. The step also reads the cache, 56 KiB per token of context, adding about 0.034 ms per 1,000 tokens; the measured rise matches this, about 1.1 ms at 32,000 tokens. For one user, decode speed is set by bandwidth ÷ bytes per token (119 tokens a second at most on the bench). More arithmetic does not help; fewer bytes or more tokens per read do.
4. **QUESTIONS:**
   - "the remaining 1.31 ms is not split here; lesson 6 opens the engine's step." The desk uses CUDA graphs, which hw0 says remove launch overhead. What is this 1.3 ms then, and is it the same in every step?
   - "decode step ≈ max( (14.14 GB + context × 57,344 B) ÷ 1,684 GB/s , 14.14 GFLOP ÷ 220.7 TFLOP/s )". Why is the arithmetic of attention over the cache left out? At 32,000 tokens, comparing one query with 32,000 keys in 28 layers is not obviously small next to 14.14 GFLOP.
   - "at 16,384 tokens it is 0.75 against 0.55 ms, 0.2 ms above, not explained here." Is this noise or something real?
   - Section 2's toy spent 25 times the read time on attention over the cache; here the desk's rise equals the read. Is FlashAttention the difference? The page never connects the two.
5. **MISCONCEPTION:** That decode is slow because the KV cache is big. For one user at these lengths the weights are 98% or more of the read; the cache matters only with many users or very long contexts, which is section 5's point.
6. **FOLLOW:** 5

---

## 5. KV cache size

1. **LOST AT:** Main line, the desk's memory paragraph: "the weights take 14.28 GiB (15.33 GB: all stored weights, the 14.14 GB that each step multiplies by plus the 1.09 GB input table that is only looked up, and about 0.1 GB more, not split here), other memory outside PyTorch 0.25 GiB, the forward pass's working memory (its activations) 0.53 GiB at peak, CUDA graphs 0.37 GiB, and the KV cache gets 12.63 GiB ..."
   - Nothing is missing in the sense of an undefined term. But GiB and GB alternate inside one sentence, with ten numbers and two "not split here" remainders. I have to stop and do sums to see the 28.22 total.
   - The figure helps, but the main line asks me to track all of it.
2. **UNEXPLAINED:**
   - "other memory outside PyTorch" (non-torch memory: what is it?).
   - "hands it out to requests in blocks" (blocks: a pointer to lesson 4).
   - "the engine preempts a running request" (preempt is not defined).
   - "until they are evicted for room".
   - "--gpu-memory-utilization 0.9".
   - "Attention variants", "Long context" (KB pages not in my reading, given as owners only).
   - "multi-head latent attention ... one compressed latent of 576 numbers" (aside).
3. **EXPLAIN BACK:** A token's cache is one key and one value per layer per key-value head: layers × 2 × KV heads × head size × bytes, which is 56 KiB for the 7B and 12 KiB for the 0.5B. The 7B is small for its size because of grouped-query attention: 4 key-value heads shared by 28 query heads, against 392 KiB if every query head had its own. vLLM reserves room for the cache once at start-up: 12.63 GiB, or 236,544 tokens, after the weights and other memory. All users' caches must fit there: 64 users at 4,096 tokens do not (57 fit), 300 at 768 do. On the desk, the cache room, not the weights or the arithmetic, limits how many long conversations run at once.
4. **QUESTIONS:**
   - "vLLM takes this room once, at start-up". Why reserve it up front rather than allocate as requests arrive? And why use only 90% of the card?
   - "so 7.22 requests at full length would fill the room". Does that mean vLLM can only run 7 requests at once? The table right after (300 users at 768) suggests not. So does a request reserve its full window or only what it uses?
   - "the 58th waits until room frees, or the engine preempts a running request". What happens to a preempted request's cache: is it thrown away and recomputed, or moved somewhere?
5. **MISCONCEPTION:** That each request reserves cache for its whole context window, so the card holds only about 7 conversations. The "7.22 requests" sentence invites this, and the lesson never says outright that a request takes only the tokens it has so far, block by block.
6. **FOLLOW:** 4

---

## 6. Latency metrics

1. **LOST AT:** Main line: "The engine's own TTFT is 1.1 ms more than its queue plus prefill: the hop from the API server to the engine core and the token's way back to the API server, not split here."
   - "API server" and "engine core" are new process names. My lesson-0 summary has only "front end". I have to guess that vLLM runs as two processes.
   - With the table's rounded numbers I get 34.3 − (0.005 + 33.1) = 1.2 ms, not 1.1.
2. **UNEXPLAINED:**
   - "API-server process stamps the request's arrival", "engine core", "arrival stamp".
   - "histograms ... on the /metrics endpoint" (aside; endpoint is known from inf0).
   - "with 64 users, other users' prompts are prefilled in the same steps as everyone's decode". The idea that a step can mix prefill and decode tokens is new. inf0's "engine step" definition makes it guessable, and it is passed to lesson 3.
   - "closed loop" (known from inf0).
   - "Server scenario", "Interactive category" (aside).
3. **EXPLAIN BACK:** For a streamed answer, TTFT is the time from sending to the first token (mostly prefill), and E2E is the time to the last token. TPOT is one request's average gap after the first token, (E2E − TTFT) ÷ (N − 1). ITL is every single gap of every request, pooled. With one user TPOT and ITL agree (9.73 ms). With 64 users they diverge: TPOT's p99 is 19.5 ms, while ITL's p99 is 132 ms, because averaging hides pauses that a reader feels. The engine's own clocks start later than the client's, so its TTFT is about 0.8 ms smaller. A latency promise has to name both the metric and the statistic.
4. **QUESTIONS:**
   - "ITL's median was 12.1 ms and its p99 132 ms". What exactly causes a 132 ms pause: a long prompt being prefilled in the same step? Lesson 3 owns it, but a one-clause mechanism here would help.
   - "Lesson 5 (scheduling and latency) turns these into latency targets". Which one does a real service promise, TPOT or ITL, and at which percentile? The MLPerf aside answers this for TTFT and TPOT only. Why does MLPerf not use ITL?
   - "TTFT is mostly prefill". Once there are many users, is it still mostly prefill, or mostly queue? Only the Check aside hints at it.
5. **MISCONCEPTION:** That TTFT is the prefill time. It is for one user alone; with others the queue and shared steps add to it, which the main line does not say.
6. **FOLLOW:** 4

---

## Summary for later

Consistent with the sections, and the "What limits a pass" table is a good closer. The decode prediction "plus about 1.3 ms" and the prefill prediction "plus a few ms" leave the overhead as a fudge, but it is honestly labelled. Nothing new is introduced except "MLA" in the terms list, which appears only in an aside. FOLLOW: 5.

---

## The three places most likely to make a newcomer give up

1. **Section 2, the long-context paragraph** ("It still rises at long lengths ... how much overlaps was not measured"). Three findings arrive in one paragraph, each with a caveat:
   - 10.6 ms of attention;
   - 25 times the read, "not the bytes", cause "not measured";
   - overlap with Python, "not measured".

   It also undercuts the clean picture "a cached step = run one token + read the cache" just before section 4 relies on it. The "explicit mask" and the unexplained FlashAttention leave the reader unable to tell toy artefact from general truth.
2. **Section 5, the vLLM memory-budget sentence.** It mixes GB and GiB, gives ten figures, and has two unsplit remainders in a single sentence. Then "7.22 requests at full length would fill the room" suggests a concurrency limit of 7.
3. **Section 3, "How much the rule explains" plus the roofline reconciliation.** It holds percentages, a second set of measured-against-rule pairs, the 1.8 against 1.33 ms remainders, and "118, which hw lesson 4 rounds to about 100". After that, the rule's table column silently omits overhead. The core idea, one read shared by n rows, is already won by then, and this paragraph makes the reader doubt it.

Smaller recurring friction: the main line carries many "not split here" / "not measured" / "not explained here" remainders (I counted about ten). Each is honest. Together they make the reader feel the model leaks everywhere.

## The single change that would help most

Move section 2's long-context breakdown (10.6 ms of attention, 0.16 copy, 0.50 repeat, 25 times the read, the overlap) into a closed aside. In the main line, keep one sentence: "It still rises at long lengths, because every step's attention works over every kept key and value; on the toy that attention is slow plain-PyTorch code; on the desk, with FlashAttention (a fused attention kernel; the page should state in a clause what it does differently), section 4 measures the rise as just the cache's read."

This keeps the main line's picture (a cached step = one token + a read of the cache) intact into section 4. It also answers the open question "what is FlashAttention and does it matter" at the one place the reader needs it.
