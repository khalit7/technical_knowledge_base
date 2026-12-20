# Cold read, lesson 1 (text_v6), as the newcomer described

Read: summ/hw0.txt, summ/hw3.txt, summ/hw4.txt, summ/inf0.txt, then text_v6.txt in order.

## Opening (Where we are, the question, You need, the first figure)

1. LOST AT: None in the main line. One small snag: "Lesson 0 left two things unexplained: why prefill handles 512 tokens for the price of a few". Lesson 0's summary already gave the step-cost rule with its crossing at 142 prompt tokens, so this reader half-knows the answer and may wonder what is new. That is not a blocker.
2. UNEXPLAINED: "FlashAttention 2 (the attention code every canonical run of the course uses)": "canonical run" is not defined until section 3 ("the course world's reference measurement"). "world numbers.json, vllm.one.*": a file tag, harmless. "the toy server ... section 1": promised, so acceptable.
3. EXPLAIN BACK: On the desk (the 7B in bf16, vLLM, one RTX 5090), lesson 0's request took 33.1 ms of prefill for 512 prompt tokens and then 9.73 ms for each answer token. Per token, a prompt token costs 0.065 ms and an answer token 150 times more. On a hand-written toy server, keeping a store between steps cut the step after 8,192 tokens from 117 ms to 14.3 ms. The lesson asks why prompt tokens are cheap, why answer tokens are dear, what is kept between steps and what keeping it costs.
4. QUESTIONS:
   - "the ratio depends on the prompt's length, section 3": which way? Does a longer prompt make prompt tokens cheaper or dearer relative to answer tokens?
   - "Prefill ... gave the first answer token; then 255 decode steps": is the first answer token's cost counted in the prefill or in decode, and does that skew the 150x comparison?
5. MISCONCEPTION: That 150 is a fixed property of the model ("prompt tokens are 150 times cheaper"), not the result of this prompt length on this card.
6. FOLLOW: 5

## 1. Autoregressive generation

1. LOST AT: None in the main line. In an aside: "DeepSeek-V3 can predict more than one token per pass": that a model can produce more than one token per pass is new and not explained (aside, optional).
2. UNEXPLAINED: "pos = torch.arange(...)" passed to model.forward: why the model needs positions is only explained in section 2's closed aside (rotary embedding). "the course world (the shared folder of models, servers, harness and measurements every lesson uses)": the nested parentheses make that sentence hard to parse. "harness" (used without definition; lesson 0 summary does not define it). "attention's work grows with the square of the length (not split here)": acceptable from the transformer page. In the sources aside: "safetensors file", "scaled-dot-product attention", "its output layer shares the input table" (tied weights, unexplained).
3. EXPLAIN BACK: A language model writes one token per forward pass over all tokens so far, then appends it and runs again. The toy server shows this loop on the 0.5B: without any carried state, each step re-runs the whole sequence through all 24 layers. Up to a few hundred tokens a step costs about 6.2 ms whatever it carries, because it is overhead-bound (launching hundreds of small kernels from Python); beyond that it grows, reaching 117 ms at 8,192 tokens. Counting positions run through the model, an answer costs N x P + N(N - 1) / 2 positions, 163,712 for 512 + 256 against 767 if each position ran once, so the work grows with the square of the answer length.
4. QUESTIONS:
   - "then the output layer ... runs for the last token only, hence the shape [1, vocabulary]": is that what Hugging Face's forward does too, or is it a choice the toy makes? (I have seen full [seq, vocab] logits from HF.)
   - "On the toy at these lengths the 213 times the work cost only 1.44 times the time": if 213 times the work costs so little extra, why should I care on a small model? (The box answers with the desk's 10.4 s, but only by forward reference.)
   - "Up to a few hundred tokens the step takes about 6.2 ms whatever it carries": the hardware course measured the same 0.5B's step at 5.77 ms; why 6.2 here? (Answered only in section 2's closed aside.)
5. MISCONCEPTION: Conflating the two quadratics in this section: the N^2 of re-running every earlier position at every step (the formula) and the n^2 of attention inside one pass (why the step grows 2.8 times from 4,096 to 8,192). A newcomer may think the cache (next section) removes both.
6. FOLLOW: 4

## 2. The KV cache

1. LOST AT: None in the main line. The sentence "(A prefill still computes one at every prompt position: each position's output there feeds the next layer, whose keys and values the cache keeps.)" needs a second read, but it is resolvable. In the main line, "section 4 measures its rise as the cache's read (within 0.03 ms, except 0.2 ms more at 16,384 tokens)" gives numbers the reader cannot yet place.
2. UNEXPLAINED: "tiles" (FlashAttention, main line: understandable but not defined). "dim=2" in the code (explained only in a closed aside on the cache's shape). In asides: "the toy's explicit mask", "Hugging Face's with a fixed-size cache" (what is a fixed-size cache, as opposed to the GrowingCache?), "rotary embedding" (explained in passing), "8 bits of precision, 7 of them stored" (mantissa bits, not defined), "CUDA events" (timing method, not defined).
3. EXPLAIN BACK: In a decode step only the newest position's output is used, so only it needs a query; and because of the causal mask, every earlier position's keys and values never change once written. So each attention layer keeps every token's key and value (the KV cache), and each step runs only the newest token through the model, appending its key and value and attending over everything kept. The prefill runs the whole prompt once and fills the cache. On the toy the step stays near 6.2 ms up to 1,024 tokens and the 256-token answer takes 1.60 s instead of 2.30 s; it still rises to 14.3 ms at 8,192 tokens because attention works over all kept keys and values. The answer is the same in exact arithmetic; in bf16 the two loops can part because different kernels add in a different order.
4. QUESTIONS:
   - "On the toy that is plain PyTorch attention, slow for reasons this lesson did not measure": the toy is supposed to show the mechanism; if its attention is 25 times slower than its bytes, why not use the same attention as the desk, or say what is slow?
   - "torch.cat appends the new token's keys and values to the ones kept": torch.cat copies the whole tensor every step; does that copy grow costly, and is that why engines do something else? (The aside's 0.16 ms partly answers.)
   - "In bf16 the two loops can part after a few tokens": if the cache changes the answer in bf16, can a served answer differ between runs of the same prompt depending on how it was batched? (Lesson 2 is promised.)
5. MISCONCEPTION: That with a cache a decode step costs the same at any context length. The cache removes recomputation, but each step still reads every kept key and value, so its cost still grows linearly with the context (the toy's 14.3 ms; section 4's rise).
6. FOLLOW: 4

## 3. Prefill

1. LOST AT: Main line: "A prompt token costs a little less than an answer token's 14.14 billion". The 14.14 billion FLOPs per answer token has not been derived at this point; the reader has 14.14 GB of weights from the opening and the "2 FLOPs per weight per token" rule, but the page does not say that 2 bytes and 2 FLOPs per weight make the GB and GFLOP figures the same number (that only comes in section 4: "one token uses each 2-byte weight for 2 FLOPs"). A reader stops to check whether 14.14 GB and 14.14 GFLOP are the same quantity or a coincidence.
2. UNEXPLAINED: "the output layer, which scores the whole vocabulary (152,064 x 3,584 weights, 1.09 GFLOP per token)": the opening subtracted "the 1.09 GB input table" from the read; now the output layer is also 1.09. The page does not say that in the 7B the output layer is a separate matrix of the same shape as the input table (while in the 0.5B the two are shared, per section 1's sources aside), so the reader may think they are the same matrix and wonder why it is both excluded from the read and included in the arithmetic. "the hardware course's lesson 6, Performance math": not in the summaries I have (only its rule, which hw0 gives). "token budget", "chunked prefill" (the latter only in the sources aside). In asides: "sparsity, halved for dense" (hw0 defines dense and sparse, fine), "request_prefill_time histogram".
3. EXPLAIN BACK: A prefill multiplies every weight matrix by a matrix with one row per prompt token, so each weight is read once and used for every row. By the step-cost rule its time is about the longer of the 8.40 ms read and n x 0.059 ms of arithmetic (13.05 GFLOP per prompt token, less than an answer token because the output layer runs only at the last position), plus overhead; the two cross at about 142 tokens. Below that a prefill costs about one read (10.2 ms for one token, 12.8 ms for 128); above it, it grows about 0.06 ms per token and runs near the card's best rate (202 TFLOP/s at 512 tokens, 91%). The rule explains 91 to 95% of the measured time from 512 to 4,096 tokens and 85% at 8,192, where attention's own n^2 arithmetic adds most of the rest. In roofline terms the intensity is 0.92 x n FLOPs per byte against the ridge of 131.
4. QUESTIONS:
   - "A single-token prefill takes 1.8 ms more than the weights' read, a decode step 1.33 ms more (9.73 against 8.40), although both carry one token" (aside): why is a 1-token prefill slower than a decode step? Is it that prefill steps are not run as CUDA graphs? Left open.
   - "a prompt longer than one engine step allows, 2,048 tokens on the desk, goes in pieces over several steps": does cutting a prompt into pieces cost anything compared with one pass, and why is the budget 2,048? (Lesson 3 is promised.)
   - "With enough tokens in the pass it is compute-bound": if prefill is already compute-bound past 142 tokens, does putting several users' prompts in one pass gain anything, or only decode benefits from batching?
5. MISCONCEPTION: That 142 tokens (or 0.065 ms per prompt token) is a property of prefill in general. It is the desk's crossing; the H200 aside gives about 223, and below the crossing a prompt token is far more expensive than 0.065 ms.
6. FOLLOW: 4

## 4. Decode

1. LOST AT: None in the main line.
2. UNEXPLAINED: "the aside" for the 16,384-token anomaly: the aside says it is not explained, which is honest but leaves the main-line reference hanging. In the context table, the header says "Context (tokens in the cache: the prompt, then the answer as it grows)" while the column values are the prompt lengths; the reader cannot tell whether "32,000" is the starting or average context of the 128 timed steps. "the sampler" (in the 1.31 ms aside; lesson 2 is promised). "GDDR7" (hw0 gives it, fine).
3. EXPLAIN BACK: A decode step carries one token, so each of the 14.14 GB of weights is read to be used for 2 FLOPs: an intensity of about 1 FLOP per byte against the ridge of 131. The read takes 8.40 ms; the arithmetic would take 0.064 ms; the measured step is 9.73 ms, so the card runs at 1.45 TFLOP/s, 0.66% of its best. The step also reads the cache, 56 KiB per token of context: 0.017 ms at 512 tokens, rising by about 0.034 ms per 1,000 tokens, which the measured rise matches within 0.03 ms at all lengths but 16,384. For one user on this model, decode is a read of the weights plus a little; faster memory, fewer bytes per step, or more tokens per read would speed it up, not more FLOPs.
4. QUESTIONS:
   - "For one user that read is small": with 64 users each at 32,000 tokens, the cache read would be 64 x 1.84 GB; does decode then become a cache read rather than a weight read? (Lesson 3 or 4, presumably; not said.)
   - "this lesson did not split it further": what is in the 1.31 ms that CUDA graphs did not remove? 13% of every step is a lot to leave unnamed. (The aside lists candidates; lesson 6 is promised.)
   - "Each cached token costs 4 x 28 x 3,584 FLOPs ... 12.8 GFLOP at 32,000": that is almost as much as the weights' 14.14 GFLOP; at a batch large enough to be compute-bound, does attention's arithmetic then matter?
5. MISCONCEPTION: Reading "memory-bound" as "bound by the KV cache". For one user the weights are 86% of the step and the cache is under 12% even at 32,000 tokens; the cache's weight comes with many users (section 5).
6. FOLLOW: 4

## 5. KV cache size

1. LOST AT: None in the main line, but the paragraph "The worked instance: the desk's card" is long and dense: 28.22 GiB, 90%, the 0.9 flag, the default without it, 14.28 GiB of weights (against the 14.14 GB used so far, converted only in an aside), 12.63 GiB, 236,544 tokens, 1.31 GiB, blocks of 64, 3,696 blocks, 32,768 context window, 7.22 requests. Each is explained, but the reader must hold all of them at once.
2. UNEXPLAINED: "14.28 GiB" against the "14.14 GB" used everywhere else: the difference (GiB against GB, plus the input table) is explained only in a closed aside, so in the main line the two numbers look like a contradiction. "blocks ... (lesson 4)": why blocks rather than one tensor per request, as the toy's GrowingCache uses, is left to lesson 4. "preempts ... to recompute it later": defined inline, the cost not. "evicted": defined inline. "Attention variants owns it ... Long context owns ...": other pages, fine.
3. EXPLAIN BACK: A token's cache is layers x 2 (key and value) x KV heads x head size x bytes: 56 KiB for the 7B, 12 KiB for the 0.5B, which the toy's tensors confirm. The 7B is small per token because of grouped-query attention: 4 key-value heads shared by 28 query heads, 7 times less than one per query head (392 KiB), a choice made when the model is trained. On the desk vLLM takes 90% of the card at start-up; after 14.28 GiB of weights and 1.31 GiB of working memory, 12.63 GiB holds 236,544 tokens in blocks of 64, shared by all users and taken as requests grow. So 57 users at 4,096 tokens fit, 64 do not, and the cache, not the weights or the arithmetic, sets how many long conversations run at once.
4. QUESTIONS:
   - "the next turn of a chat sends the whole conversation again": why is a chat API stateless like that, and does every turn really pay a fresh prefill when prefix caching misses?
   - "or the engine preempts a running request, taking its blocks back to recompute it later": how does the engine choose between making the 58th user wait and preempting someone, and what does the recompute cost the preempted user?
   - "GQA is a choice made when the model is designed and trained": does sharing key-value heads cost quality? Why not 1 key-value head?
5. MISCONCEPTION: That "57 users fit" is the desk's concurrency limit. It is for 4,096-token users; at 768 tokens about 300 fit, and the limit is tokens kept, not users.
6. FOLLOW: 4

## 6. Latency metrics

1. LOST AT: Main line: "When requests finish, their users send new prompts, and vLLM fills the rest of the step's token budget (at most 2,048 tokens per step, its default here) with pieces of those waiting prompts." This is the first time one engine step mixes 64 decode tokens with prompt pieces of other requests. Until now a prefill and a decode step were separate passes; nothing says how one pass can carry both (rows from different requests, each attending to its own cache). Lesson 0's summary defines an engine step with rows from different requests, so the idea is not foreign, but the mixing of prefill pieces into decode steps is new and is exactly what the 132 ms ITL rests on. The full explanation of the 132 ms is in an aside that leans on lesson 3's step table (11.24 ms, contexts of 288), which this reader has not seen.
2. UNEXPLAINED: "the step's token budget": defined only in section 3's closed aside ("which lesson 3, Batching explains"); a reader who skipped that aside meets it here as a bare term. "running request" (as against waiting). In asides: "lesson 3's 11.24 ms for a step of 64 requests", "288 in lesson 3's step table", "the sweep of lesson 3": numbers from a lesson the reader has not read, used as known. "max_num_batched_tokens". "standard deviation" (fine). "/metrics endpoint" (endpoint known from lesson 0). "Server scenario", "Interactive" (MLPerf aside).
3. EXPLAIN BACK: TTFT is from sending the request to its first token; TPOT is a request's time after its first token divided by its remaining tokens, one value per request; ITL is every single gap between consecutive tokens, pooled over all requests; E2E = TTFT + (N - 1) x TPOT, 2,516 ms on the desk. vLLM also records its own TTFT, queue and prefill times from the API server's arrival stamp, so its TTFT (34.26 ms) is a little under the client's (35.1 ms); alone, TTFT is a prefill plus about 2 ms and TPOT a decode step. With 64 users most steps carry only the 64 decode tokens (about 12 ms), but some also carry pieces of new prompts and take about 128 ms; TPOT averages those pauses away (p99 19.5 ms) while ITL shows them (p99 132 ms). A promise has to say which metric and which statistic it is about.
4. QUESTIONS:
   - "That step takes about as long as a 2,000-token prefill, about 128 ms ... and every user in it waits that long for their next token": why would the engine let one step stall 64 users for 128 ms; could it use a smaller budget, and what would that cost? (Lesson 5 is promised for targets, not for this choice.)
   - "Its TTFT starts when the API server stamps the request's arrival": for a real remote user, the network adds to the client's TTFT too; which TTFT does a service promise usually mean, the engine's or the user's?
   - "Benchmarks quote TPOT because one number per request gives an answer's overall speed ... a user reading along feels each ITL pause": so which should I put in a latency target for a chat product? The page defers this to lesson 5.
5. MISCONCEPTION: That a low p99 TPOT means users never see long pauses. At 64 users the p99 TPOT was 19.5 ms while single gaps of 132 ms were common enough to set the p99 ITL.
6. FOLLOW: 3

## Summary for later

1. LOST AT: None.
2. UNEXPLAINED: None new; "ridge point", "matmul" appear in the terms list and were defined. "lesson 2 ... (the sampler)": promised.
3. EXPLAIN BACK: Generation is one token per pass; without a cache the work grows with the square of the answer, with one every layer keeps each token's key and value and a step runs only the newest token. Prefill shares one read of the weights among all prompt tokens and is compute-bound past about 142 tokens; decode reads all weights per token and is memory-bound, at 8.40 ms plus 0.034 ms per 1,000 tokens of cache plus about 1.3 ms. A token's cache is layers x 2 x KV heads x head size x bytes, 56 KiB for the 7B; the desk keeps 236,544 tokens. TTFT, TPOT and ITL measure different things and a promise must name one.
4. QUESTIONS:
   - "Lesson 3 then puts many users into one step ... until the arithmetic or the cache room runs out": which runs out first on the desk at 512 + 256 tokens? (Lesson 0's summary says the engine's 256-request cap, then the cache; this lesson does not connect them.)
   - "8.40 ms plus 0.034 ms per 1,000 tokens of cache, plus about 1.3 ms at short contexts": what happens to the 1.3 ms at long contexts?
5. MISCONCEPTION: That decode's cost is fixed at 9.73 ms per token on the desk under any load; the summary's numbers are all for one user.
6. FOLLOW: 5

## The three places most likely to make a newcomer give up

1. Section 6, the paragraph "How the desk serves 64 users" and the aside "Why is one gap 132 ms?": steps that mix 64 decode tokens with prompt pieces are introduced in two sentences, the token budget was defined only in a section 3 aside, and the explanation of the key 132 ms and 18.3 ms numbers leans on lesson 3's step table, which the reader has not seen.
2. Section 3, the paragraph "The idea: one read, n uses": in one paragraph the reader meets 13.05 against 14.14 GFLOP, the output layer running only at the last position, 142 against 131, and a cross-reference to the hardware course's lesson 6; and "an answer token's 14.14 billion" FLOPs appears before the page says why it equals the 14.14 GB read (2 bytes and 2 FLOPs per weight), while the output layer's 1.09 is easily confused with the input table's 1.09 GB excluded in the opening.
3. Section 5, the paragraph "The worked instance: the desk's card": a dozen memory figures in one paragraph, with 14.28 GiB of weights in the main line against the 14.14 GB used everywhere else, reconciled only in a closed aside.

## The single change that would help most

In section 6, before "Why both TPOT and ITL", show the 64-user case concretely: one sentence on how a single pass carries tokens of different requests (each row attends only to its own request's cache, so one weight read serves a decode token of one user and a prompt piece of another), then a small drawn or tabulated sequence of steps (several decode-only steps of about 12 ms, then one mixed step of 64 decode tokens plus about 1,984 prompt tokens at about 128 ms), with each user's gaps marked. The TPOT-against-ITL difference, the lesson's last core idea, would then rest on something the page shows rather than on a forward reference to lesson 3.
