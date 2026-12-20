# Cold read, inference lesson 1 (text_v5)

Reader: ML engineer, knows training, the transformer from zero, and only what summ/hw0, hw3, hw4 and inf0 say.

## Opening (Where we are, What it took on trust, This lesson's question, the first figure)

1. LOST AT: None in the main line. The opening recalls lesson 0 well (the desk, the 7B, 14.14 GB, the 8.40 ms floor all match inf0's summary), and the 150-times puzzle is clear and motivating.
2. UNEXPLAINED:
   - "vLLM 0.35.0 with FlashAttention 2 (the attention code every canonical run of the course uses)" (first figure caption): what FlashAttention is waits until section 2; "canonical run" is not defined until section 3 ("lesson 0's canonical run, the course world's reference measurement").
   - "world numbers.json, vllm.one.*" (caption): a source tag that reads like noise to a learner.
   - "the course's toy server ... section 1": introduced by forward reference only (fine, it is promised).
3. EXPLAIN BACK: Lesson 0 sent one 512-token prompt to the desk (the 7B in bf16 on one RTX 5090, served by vLLM) and got 256 tokens back: one prefill pass over the whole prompt, then 255 decode passes of one token each. Each decode step must read the 14.14 GB of multiplied weights, so it cannot beat 8.40 ms. Per token, prefill cost 0.065 ms and decode 9.73 ms, 150 times more. Lesson 0 named a store, the KV cache, that lets decode process only the newest token; on the toy, without that store, the token after 8,192 others took 117 ms, with it 14.3 ms. This lesson asks why prompt tokens are cheap, answer tokens dear, and what the store holds and costs.
4. QUESTIONS:
   - "A prompt token is 150 times cheaper than an answer token, on the same model and the same card." Does that hold for a short prompt too, or only for 512 tokens? (Section 3 answers: no, a 1-token prefill costs 10.2 ms; the opening could hint that this depends on the prompt's length.)
   - "without that store the token written after 8,192 others took 117 ms; with it, 14.3 ms": why does it still rise from 6.2 to 14.3 ms with the store, if the store removes the recomputation?
5. MISCONCEPTION: That every prompt token always costs 0.065 ms, i.e. a prompt token is always 150 times cheaper, whatever the prompt's length.
6. FOLLOW: 5

## 1 Autoregressive generation

1. LOST AT: None in the main line. The loop is readable for a PyTorch user and the table is clear.
2. UNEXPLAINED:
   - "the course world (the shared folder of models, servers, harness and measurements every lesson uses) records the toy's step as overhead-bound": the nested parenthesis makes the sentence hard to parse; not a knowledge gap.
   - "from 4,096 to 8,192 tokens it grows 2.8 times, faster than the tokens, as attention's work grows with the square of the length (not split here)": a reader can infer the n-squared from the transformer page, but nothing says how much of the 117 ms is attention.
   - "on the desk's 7B the same waste would cost about 10.4 s against 2.5 s, section 3" (Tempting box): a number from a later section.
   - "DeepSeek-V3 can predict more than one token per pass" (aside): unexplained, but in an aside and flagged as unknown.
3. EXPLAIN BACK: Autoregressive generation writes one token per forward pass; each pass runs over all tokens so far, the output layer scores the vocabulary only at the last position, and the chosen token (here the highest score) is appended. Done naively, each step recomputes every earlier position, so the positions processed for P prompt and N answer tokens are N × P + N(N − 1) ÷ 2, 163,712 for 512 + 256 against 767 if each went through once. On the toy (the 0.5B in plain PyTorch) a step stays at about 6.2 ms up to a few hundred tokens because it is overhead-bound (launching hundreds of small kernels from Python), then grows to 117 ms at 8,192 tokens. The toy's fixed overhead hides much of the waste (2.30 s against 1.60 s for the whole answer), but the work still grows with the square of the length.
4. QUESTIONS:
   - "Up to a few hundred tokens the step takes about 6.2 ms whatever it carries." The hardware course's lesson 0 measured this same 0.5B's step at 5.77 ms; is that the same thing? (Answered only in a closed aside of section 2.)
   - "the 213 times the work cost only 1.44 times the time": if the waste is hidden on the toy, would it also be hidden on a big model, or on a datacenter GPU with far more arithmetic? (The 10.4 s figure answers it for the desk, but only by forward reference.)
   - "a 'position processed' is one token run through all the layers once": does every position processed cost the same? At long lengths attention makes later positions dearer, so is 213 times an under-estimate of the work?
5. MISCONCEPTION: That the no-cache waste does not matter in practice, because on the toy it only cost 1.44 times the time.
6. FOLLOW: 5

## 2 The KV cache

1. LOST AT: Main line, the Tempting box: "It stores what every attention layer computed from them: a key and a value per layer, for each of its key-value heads (section 5)." From the transformer page I know heads, each with its own keys and values; "key-value heads" as a separate count from query heads is new and is only explained in closed asides here and in section 5. A smaller stumble earlier: "Nothing else of the earlier positions is needed later: a layer's output at an earlier position mattered only as the next layer's input there, and that next layer's keys and values for it are cached too." It is correct but needs two reads.
2. UNEXPLAINED:
   - "key-value heads" (main line, Tempting box), and "12,288 bytes per token (section 5)": both forward references.
   - "GrowingCache", "cache.update(i, k, v)": readable from the code, fine.
   - "pos" passed to model.forward: why a position must be passed is only explained in the closed aside (rotary embedding).
   - "FlashAttention, a fused attention kernel that brings keys and values from memory in tiles": "tiles" and "fused" are understandable from hw0 (fusion), acceptable.
   - "section 4 measures its rise as the cache's read (within 0.03 ms, except 0.2 ms more at 16,384 tokens)": numbers with no context yet.
   - "the token written after 8,192 others took 117 ms; with it, 14.3 ms ... slow for reasons this lesson did not measure": the reason for the toy's rise is left open even in the aside ("which part ... was not measured").
3. EXPLAIN BACK: Only the newest position's output is used, and because of the causal mask every earlier position's keys and values depend only on tokens that never change, so each layer can keep its keys and values and a step can run only the newest token. The prefill runs the whole prompt once and fills this cache; each decode step computes the newest token's query, key and value, appends the key and value (torch.cat on the tokens axis) and attends over everything kept. On the toy the step then stays at about 6.2 ms up to 1,024 tokens (1.60 s for the answer instead of 2.30 s), rising to 14.3 ms at 8,192 because attention still works over every kept key and value. The answer is the same in exact arithmetic; in bf16 different kernels round differently, which can change a greedy choice. The cache stores computed keys and values, not tokens, and trades recomputation for memory and reads.
4. QUESTIONS:
   - "torch.cat appends the new token's keys and values to the ones kept": does that copy the whole cache every step, and is that not itself a growing cost? (The aside gives 0.16 ms, but the main line raises it.)
   - "Only the newest position's output is used: its scores pick the next token. So only the newest position needs a query." What about the prefill: does it compute queries for all prompt positions even though only the last one's output is used?
   - "In bf16 the two loops can part after a few tokens": if the cached loop gives a different answer from the uncached one, which is "right", and does a serving engine guarantee the same answer for the same prompt?
5. MISCONCEPTION: That the KV cache stores the tokens (the box addresses it), or, more likely after this section, that with a cache a decode step costs nothing that grows with length.
6. FOLLOW: 4

## 3 Prefill

1. LOST AT: Main line: "The other is the arithmetic, which grows with the rows: 13.05 billion FLOPs ... per prompt token". Where 13.05 comes from is not shown: I can get 14.14 GFLOP from 2 FLOPs per weight times 7.07 billion multiplied weights (14.14 GB ÷ 2 bytes), but to get 13.05 I must know the output layer is 1.09 billion FLOPs, i.e. the same size as the 1.09 GB input table, which the page never says (the derivation is only in the closed "Sources" aside). I have to take 13.05 on trust or reverse-engineer it.
2. UNEXPLAINED:
   - "the hardware course's lesson 6, Performance math": not among the lessons I read; the rule itself (2 FLOPs per weight per token) is in hw0's summary, so only the reference is unknown.
   - "33.1 ms in lesson 0's run (32.8 ms in this sweep's table)": two numbers for the same thing in the same formula block; explained, but the switching costs attention.
   - "the engine's scheduler ... put it into a step": "step" when one request is alone is fine; "scheduler" is defined inline.
   - "about 210 trillion FLOPs a second (attention's arithmetic counted)": how attention's arithmetic was counted is in an aside only.
   - "attention's own arithmetic ... (under 1% of the arithmetic at 512 tokens, 11% at 8,192)": the formula behind it is only in a closed aside, yet the lesson's goals and summary rely on it ("plus attention's own arithmetic beyond").
   - The definition says prefill is "a request's first forward pass, over all its prompt tokens at once", but the closed aside says prompts over 2,048 tokens are prefilled in pieces over several steps. The main line's table runs to 8,192 tokens without saying so.
3. EXPLAIN BACK: Prefill is one pass over the whole prompt that fills the cache and gives the first answer token. Every weight is read once and used for every prompt token, so by the step-cost rule a prefill takes about the longer of the 8.40 ms read and n × 0.059 ms of arithmetic (13.05 GFLOP per prompt token at 220.7 TFLOP/s), plus overhead; the two cross at about 142 tokens, which in roofline terms is where the intensity 0.92 × n reaches the ridge of 131. On the desk 1 token costs 10.2 ms and 128 tokens 12.8 ms, while 512 tokens take 33.1 ms at 202 TFLOP/s, 91% of the card's best. The rule explains 91 to 95% from 512 to 4,096 tokens and 85% at 8,192, where attention's arithmetic, growing with the square of the prompt, adds most of the rest.
4. QUESTIONS:
   - "A single-token prefill takes 1.8 ms more than the weights' read, a decode step 1.33 ms more (9.73 against 8.40), although both carry one token." (aside) Why is a 1-token prefill slower than a decode step on the same engine? Is the prefill not replayed as a CUDA graph?
   - "Prefill: a request's first forward pass, over all its prompt tokens at once": if a long prompt is split into 2,048-token pieces, is that still "one pass", and does splitting cost anything?
   - "Arithmetic has grown faster than memory bandwidth, so the crossing moves up on each newer chip." (aside) Then on a datacenter GPU, is a 128-token prompt still memory-bound, and does the 150-times gap shrink?
5. MISCONCEPTION: That prefill is always compute-bound (the core idea's title says "Prefill: compute-bound"), when on the desk any prompt under about 142 tokens is set by the weights' read, and on an H200 under about 223.
6. FOLLOW: 4

## 4 Decode

1. LOST AT: None in the main line. The formula, the 86% and the 0.66% follow directly from section 3 and the hardware summaries.
2. UNEXPLAINED:
   - "the remaining 1.31 ms ... this lesson did not split it further": stated as unknown; acceptable, but it is 13% of the step.
   - "at 16,384 tokens it is 0.75 against 0.55 ms (the aside)": the aside says it is not explained either.
   - "lesson 8", "lesson 10", "lesson 3": forward references, fine.
   - "GDDR7" (aside): from hw0 and hw3, known.
3. EXPLAIN BACK: A decode step carries one token, so each 2-byte weight is used for 2 FLOPs, an intensity of about 1 against a ridge of 131: the step is memory-bound. On the desk it takes 9.73 ms, of which reading the weights is 8.40 ms, the cache a little more, and the arithmetic would be 0.064 ms; it runs at 1.45 TFLOP/s, 0.66% of the card's rate. The step also reads the KV cache, 56 KiB per token of context, which adds about 0.034 ms per 1,000 tokens, matching the measured rise to within 0.03 ms (1.12 ms at 32,000 tokens), so for one user decode is a read of the weights plus a little. Speeding up decode for one user needs faster memory or fewer bytes per token, not more FLOPs.
4. QUESTIONS:
   - "vLLM replays its decode steps as CUDA graphs ... so the remaining 1.31 ms is not kernel launching one by one from Python": then what is it? The hardware summary (hw0) attributed a similar gap to small kernels running below full speed; is it the same here?
   - "for one user on this model, decode is a read of the weights, plus a little": does this still hold when many users share a step, each with its own cache? (hw4 says long contexts cap the intensity below the ridge at any batch; the lesson does not connect to it.)
   - "the arithmetic, if it ran at the card's best rate and did not overlap the read, would be under 1%": does the arithmetic actually overlap the read inside one step, and is that why max() is the right combination rather than a sum?
5. MISCONCEPTION: That the KV cache's read is the main cost of decode (from the lesson's focus on the cache), when for one user on the desk it is 0.2% of the read at 512 tokens and 11.5% at 32,000.
6. FOLLOW: 5

## 5 KV cache size

1. LOST AT: Main line: "Its start-up log on the desk: of a 28.22 GiB budget (90% of what it sees on the card, --gpu-memory-utilization 0.9, a setting the course pins: the 10% left is a margin for memory vLLM does not measure, such as other programs on the card; vLLM 0.35's own default sizes the cache from all the memory it finds free), the weights take 14.28 GiB (15.33 GB: ...)". The sentence nests three parentheses, and "vLLM 0.35's own default sizes the cache from all the memory it finds free" reads as if the default is not 90%, but does not say whether the course's setting gives more room or less than the default. I also have to reconcile three weight figures (14.14 GB read, 15.33 GB stored, 14.28 GiB) in one sentence.
2. UNEXPLAINED:
   - "the width 3,584": the transformer page likely calls it the model dimension; "width" is understandable.
   - "Attention variants owns it and its relatives; Long context owns the cache's growth": pages I do not know; pointers only.
   - "blocks, fixed pieces of 64 tokens' keys and values, as each request grows (lesson 4)": introduced, explained later; acceptable.
   - "preempts a running request, taking its blocks back to recompute it later": defined inline.
   - "prefix caching is on (vLLM's default), a finished request's blocks stay in memory": fine, but it contradicts the section's motto (below).
   - "236,544 tokens": 12.63 GiB ÷ 56 KiB gives about 236,490 by hand; the small mismatch (whole blocks) is not said.
3. EXPLAIN BACK: One token's cache is layers × 2 × KV heads × head size × bytes: for the 7B, 28 × 2 × 4 × 128 × 2 = 57,344 B (56 KiB), for the 0.5B 12 KiB, which the toy's tensors confirm. The 7B keeps so little because of grouped-query attention: 4 key-value heads shared by 28 query heads; one per query head would need 392 KiB. On the desk vLLM takes a 28.22 GiB budget at start-up: 14.28 GiB of weights, 1.31 GiB of working memory and 12.63 GiB of cache room, 236,544 tokens, handed out in 64-token blocks. So 64 users at 4,096 tokens (14.0 GiB) do not fit, 57 do; the cache, not the weights, sets how many long conversations run at once.
4. QUESTIONS:
   - "Every token in flight costs 56 KiB of GPU memory until its request ends." But the paragraph just before says that with prefix caching "a finished request's blocks stay in memory ... until they are evicted". Which is it: does the memory free when the request ends or not?
   - "the next turn of a chat sends the whole conversation again": why does the server not simply keep a conversation's cache between turns, and how long does prefix caching keep it?
   - "GQA is a choice made when the model is designed and trained, not a serving setting": does sharing key-value heads cost quality, and could a server shrink an existing model's cache some other way? (The fp8 aside hints at one.)
5. MISCONCEPTION: That a request reserves its full 32,768-token window (or its 56 KiB × max tokens) when it starts; the page says it does not, but only in one clause at the end of a long paragraph.
6. FOLLOW: 4

## 6 Latency metrics

1. LOST AT: Main line: "The scheduler (section 3) now and then puts pieces of new prompts into a step beside everyone's decodes, and every user in that step waits for them." From inf0 I know only static batching (a batch fixed until its longest request ends). A step that mixes running users' decode tokens with pieces of new prompts that join mid-flight is a new mechanism: section 3 mentioned the scheduler and, only in a closed aside, the 2,048-token budget and prompts read in pieces. I cannot picture how 64 users are served in one step with new prompts joining, so the p99 numbers that follow (19.5 against 132 ms) are hard to believe from the main line. It also clashes with the summary's "The desk serves one user at a time".
2. UNEXPLAINED:
   - "ITL": new and defined; fine.
   - "vllm:time_to_first_token_seconds, ... histograms": the names are fine; "histogram" as a metric type is not explained but guessable.
   - "pieces of new prompts", "a step beside everyone's decodes": see LOST AT (chunked prefill and requests joining a running batch are not taught yet).
   - "With 64 users on the desk": how the 64 were run (a closed loop, 512 in and 256 out) is only in the aside.
   - "lesson 3's 11.24 ms for a step of 64 requests", "lesson 3's step table" (aside): numbers from a lesson I have not read.
   - "1.53 ms in this lesson's prefill sweep; 1.1 to 4.4 ms across the sweep's prompt lengths": ranges without a figure.
3. EXPLAIN BACK: TTFT is the time from sending a request to its first token, TPOT one request's time after the first token divided by its remaining tokens, ITL every single gap between consecutive tokens pooled over all requests, and E2E = TTFT + (N − 1) × TPOT (35.1 + 255 × 9.73 = 2,516 ms on the desk, as measured). vLLM's own clock starts when its API server stamps the request, so its TTFT (34.26 ms) is a little below the client's (35.1 ms); of it, queueing was 0.005 ms and prefill 33.14 ms. For one user TPOT and ITL agree at 9.73 ms; with 64 users they part, because occasional steps that also carry pieces of new prompts make every user in them wait: p99 TPOT 19.5 ms, p99 ITL 132 ms. A latency promise has to name which metric and which statistic.
4. QUESTIONS:
   - "The scheduler (section 3) now and then puts pieces of new prompts into a step beside everyone's decodes": why not run new prompts in a separate step, or keep them out until the decodes finish? Is mixing them a choice, and what does it trade?
   - "A user reading along feels the pauses.": so which should a service promise, TPOT or ITL, and which do real benchmarks use? (The MLPerf aside uses TPOT, which seems to hide exactly the pauses the page says users feel.)
   - "Under load the queue and steps shared with other users add to both; lesson 5 measures that.": with 64 users, how much did TTFT grow? The page gives TPOT and ITL at 64 users but not TTFT.
5. MISCONCEPTION: That TPOT is what a user feels between tokens; or, from the "64 users" paragraph read without the aside, that 64 users simply make every step 13 times slower.
6. FOLLOW: 3

## Summary for later

1. LOST AT: Main line: "beyond that add attention's 2 × 28 × 3,584 × n² FLOPs, which gives 545 ms against 568.1 measured at 8,192". This formula and the 545 ms appear in the main line of section 3 only as "attention's own arithmetic, which grows with the square of the prompt"; the formula itself was in a closed aside, so a reader who skipped asides meets it here for the first time.
2. UNEXPLAINED:
   - "2 × 28 × 3,584 × n²": see above.
   - "What is still broken. The desk serves one user at a time": contradicts section 6's 64-user measurement on the same desk, unless the reader understands "the desk" here as the lesson's setting rather than vLLM's ability.
   - "up to about 2,000 tokens": section 3 said the rule explains 91 to 95% up to 4,096, so why 2,000 here? (Possibly the 2,048 budget, which is in an aside.)
3. EXPLAIN BACK: Generation writes one token per pass; without a cache work grows with the square of the length, with a KV cache each step runs one token and reads the kept keys and values. Prefill shares one weight read across all prompt tokens and is compute-bound past about 142 tokens; decode reads all 14.14 GB per token and is memory-bound, plus 0.034 ms per 1,000 tokens of cache. The cache per token is layers × 2 × KV heads × head size × bytes (56 KiB for the 7B), and on the desk 236,544 tokens fit. TTFT, TPOT and ITL measure the first wait, a request's mean gap and every gap; their tails differ under load.
4. QUESTIONS:
   - "lesson 3 then puts many users into one step, so that one read of the weights serves them all, until the arithmetic or the cache room runs out": which runs out first on the desk at 512 + 256 tokens?
   - "Overhead ... a small model, little work per pass": does the desk's 1.31 ms overhead per decode step count as this third limit, or is it something else?
5. MISCONCEPTION: That the three limits in the table are properties of the model (the toy is "overhead", the 7B is "memory"), rather than of the pass: the same 7B is compute-bound in prefill and memory-bound in decode.
6. FOLLOW: 4

## Where a newcomer is most likely to give up

1. Section 6, the 64-user paragraph: it relies on steps that mix running users' decodes with pieces of new prompts (requests joining a running batch, prompts split into pieces), which the main line has not taught (only closed asides in sections 3 and 6), and it clashes with "The desk serves one user at a time" in the summary.
2. Section 5, the vLLM memory paragraph: three nested parentheses, three weight sizes (14.14 GB, 15.33 GB, 14.28 GiB), GB against GiB, and an unclear remark about vLLM's default memory setting, all in one sentence; then the motto "until its request ends" contradicts the prefix-caching paragraph just above it.
3. Section 3, the numbers: 13.05 against 14.14 GFLOP (13.05 never derived in the main line), 131 against 142 tokens, 33.1 against 32.8 ms from two runs in one formula block, and a definition ("over all its prompt tokens at once") that the aside quietly contradicts for prompts over 2,048 tokens.

## The single change that would help most

In section 6's main line, before the 64-user numbers, add two or three sentences that say plainly how the desk serves 64 users: vLLM's engine step holds one decode token for every running request, and, when a request finishes, it fills the rest of the step's 2,048-token budget with a piece of a waiting prompt (lesson 3 teaches this), so that step is as slow as a prefill of about 2,000 tokens (about 128 ms) for everyone in it. And change the summary's "The desk serves one user at a time" to "This lesson served the desk one user at a time".
