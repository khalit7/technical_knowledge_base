# Cold read, lesson 1 (text_v1)

Reader: an ML engineer (PyTorch, transformers, has used an LLM API and HF transformers) who knows only the summaries of hardware lessons 0, 3, 4 and inference lesson 0.

---

## Where we are (opening, hero table, core ideas)

1. **LOST AT** (main line, mild): "And on a server written by hand without that store, the token written after 8,192 others took 117 ms instead of 14.3 ms." The paragraph has just given the desk's 9.73 ms per answer token, and now a token *with* the store costs 14.3 ms. Nothing says this is a different, smaller model (the 0.5B on the toy server) running in plain PyTorch, so the two numbers look contradictory until section 1 and 2. A smaller snag: "the 14.14 GB of weights the model multiplies by" for a model of 7.6 billion bf16 parameters (15.2 GB). Lesson 0's summary used "multiplied weights" too, but never said which weights are left out or why.
2. **UNEXPLAINED**: "a server written by hand" (which model?); "14.14 GB of weights the model multiplies by" against 7.6 B × 2 bytes; "canonical run" ("the attention code every canonical run of the course uses"); "world numbers.json, vllm.one.*"; "FlashAttention 2" (only glossed as "the attention code"); "for the price of a few" (made exact only in section 3, as 3.2 times).
3. **EXPLAIN BACK**: Lesson 0 served one request (512 prompt tokens, 256 answer tokens) on the desk: the 7B in bf16 under vLLM on one RTX 5090. Prefill ran the whole prompt in one pass, then 255 decode steps each made one token, and each step must read 14.14 GB of weights, so it cannot take less than 8.40 ms. Counted per token, a prompt token cost 0.065 ms and an answer token 9.73 ms, 150 times more. Without the stored keys and values, a hand-written server took far longer per token at long lengths. The lesson asks why prompt tokens are cheap, what is kept between steps, and what keeping it costs.
4. **QUESTIONS**:
   - "on a server written by hand without that store, the token written after 8,192 others took 117 ms instead of 14.3 ms": is this the same model and card as the 9.73 ms? If it is, why is a token with the store slower than 9.73 ms?
   - "Every decode step reads ... the 14.14 GB of weights the model multiplies by": which weights does the model not multiply by, and why are they not read?
   - "the first is slow, the rest fast", yet per token the first is the cheap one: which framing matters to a user, the 35.1 ms wait or the 0.065 ms per token?
5. **MISCONCEPTION**: that 14.3 ms and 117 ms are desk (7B, vLLM) numbers, so that the KV cache made the desk's step *slower* than lesson 0's 9.73 ms.
6. **FOLLOW**: 4

---

## 1. Autoregressive generation

1. **LOST AT** (main line, mild): "against 512 + 255 = 767 if each position went through the model once". The obvious count is 512 + 256 = 768, and the page does not say why the last answer token is never run. It becomes clear only in section 2's drawing (4 + 3 = 7). Everything else follows.
2. **UNEXPLAINED**: "255" in "512 + 255 = 767" (why not 256); "logits ... [1, vocabulary]" (does this forward return scores only for the last position, unlike HF's [1, n, vocab]?); "the course world records the toy's step as overhead-bound" ("course world" is jargon); "Lesson 0's sketch of a generation loop passed something called kv" (not in lesson 0's summary, so this reader has never seen it); "random token ids" (why random?); "revision 7ae5576", "safetensors" (aside, fine for this reader).
3. **EXPLAIN BACK**: A language model writes one token per forward pass, and each pass runs over everything so far. Only the last position's scores pick the next token, which is appended to the input. Done naively, every step recomputes every earlier position. On the toy server (the 0.5B in plain PyTorch) a step stays at about 6.2 ms, set by overhead, up to a few hundred tokens, then grows to 117 ms at 8,192. The positions processed grow as N × P + N(N − 1)/2, 213 times the necessary 767 for 512 + 256, so the work grows with the square of the answer's length.
4. **QUESTIONS**:
   - "Up to a few hundred tokens the step takes about 6.2 ms whatever it carries": hardware lesson 0 measured the same 0.5B's eager step at 5.77 ms. Is 6.2 ms the same thing, and why do they differ?
   - "Beyond that, the step grows with the length: 8,192 tokens take 117 ms": once overhead is no longer the limit, what is? Arithmetic over 8,192 rows, attention's n², or memory?
   - "213 times the work cost only 1.44 times the time": then on the toy, is the cache even worth its memory for short answers?
5. **MISCONCEPTION**: that the toy's near-flat step time (6.2 ms up to a few hundred tokens) means the waste is small, so the "square of the length" is only theoretical; the page's 1.44-times-the-time remark can reinforce it.
6. **FOLLOW**: 4

---

## 2. The KV cache

1. **LOST AT** (main line, code caption): "Each layer of the 0.5B keeps its keys and values in 2 groups, its key-value heads". From the transformer page this reader expects every head to have its own key and value. "2 groups" and "key-value heads" appear before the page says the 0.5B has 14 query heads, and the main text then sends the reader to "the aside below" for why the heads are repeated. The paragraph "Why the toy repeats its key-value heads" follows a closed aside but reads like a main paragraph, so it is unclear whether it is skippable.
2. **UNEXPLAINED**: "key-value heads" and "2 groups" (before GQA is defined); "GrowingCache" (shown, fine); "repeating its key-value heads" / "repeat_interleave" (main text sends to an aside); "the toy's fixed cost" set against the "10.6 ms of GPU time" (how the two combine); "input table plus its position" (aside; Qwen2.5 uses rotary embeddings, which section 5's aside says are applied to keys, not added to the input); "Hugging Face's generate()" (known); "identical_prefix_bf16: 4" (aside).
3. **EXPLAIN BACK**: Only the newest position needs a query, because only its scores are used. Because of the causal mask, every earlier position's keys and values never change once written. So each attention layer keeps every token's key and value in GPU memory (the KV cache). The prefill fills it, and each later step runs only the new token, appends its key and value, and attends over everything kept. On the toy the step stays at about 6.2 ms up to 1,024 tokens and reaches 14.3 ms at 8,192, mostly attention reading the cache. The answer is identical in exact arithmetic; in bf16 a different order of additions can flip a near-tie.
4. **QUESTIONS**:
   - "timed alone, the toy's 24 attention layers took 10.6 ms of GPU time at 8,192 tokens": if the fixed cost is 6.2 ms and attention adds 10.6 ms (plus 0.66 ms of copy and repeat), why is the step 14.3 ms and not about 17.5? (The answer, that CPU launch time and GPU time overlap, is in hardware lesson 4's max formula, but the page does not say it.)
   - "torch.cat's copy of the cache": does every step copy the whole cache to a new tensor? Is that how real engines do it, or only the toy?
   - "So why does the desk's pass over 512 prompt tokens take only 3.4 times as long as a pass over one answer token?" Section 3 then says "3.2 times a pass over one token". Which is it? (The two compare against different one-token passes: a decode step and a 1-token prefill.)
5. **MISCONCEPTION**: "with the cache, the output is always identical", because the "So far" says "and the answer is the same", while the main text and aside say bf16 runs can diverge from the fifth token. Second most likely: that the cache stores the tokens (the page's own warning box addresses it).
6. **FOLLOW**: 4

---

## 3. Prefill

1. **LOST AT**: None in the main line. A mild stumble: "13.05 billion FLOPs ... per prompt token" against "an answer token's 14.14 billion". The reason (output layer only at the last position) is given, but the reader cannot check 14.14 or 13.05 against the model's 7.6 billion parameters without the multiplied-weights count, which is in the sources aside.
2. **UNEXPLAINED**: "the hardware course's lesson 6, Performance math" (not in this reader's summaries, though the 2-FLOPs-per-weight rule is in hardware lesson 0's); "matmul" (glossed); "(attention's arithmetic counted)" for "about 210 trillion FLOPs a second" (how it is counted is only in the aside); "token budget", "engine step" (aside; "engine step" is from lesson 0); "chunked prefill" (sources aside only); "prefix caching on ... the prefix cache found no hits" (sources aside).
3. **EXPLAIN BACK**: In a prefill every weight matrix multiplies a matrix with one row per prompt token, so each weight is read once and used for every token. The step-cost rule gives prefill ≈ max(8.40 ms read, n × 0.059 ms arithmetic) + overhead, crossing at about 142 tokens, which is where the intensity 0.92 × n reaches the ridge of 131. Below that a prefill costs about one read (10.2 ms for 1 token, 12.8 for 128). Above it, it grows with n and runs near the card's best rate (202 TFLOP/s at 512 tokens, 91%). The rule explains 85 to 95% of the measured time; the rest is attention's n² arithmetic and overhead.
4. **QUESTIONS**:
   - "here n × 13.05 GFLOP for 14.14 GB read, 0.92 × n FLOPs per byte": hardware lesson 4 said one 128-token prompt has an intensity of "about 100", but 0.92 × 128 = 118. Are these the same count?
   - "a prompt longer than that is prefilled in pieces of 2,048 over several steps": does each piece read the weights again, and does that make long prompts slower than one big pass would?
   - "A single-token prefill takes 1.8 ms more than the read, against 1.33 ms for a decode step": a 1-token prefill and a decode step both run one token. Why are they different at all?
5. **MISCONCEPTION**: that prefill is always compute-bound (the heading says "Prefill: compute-bound"), when short prompts under about 142 tokens are memory-bound on the desk.
6. **FOLLOW**: 4

---

## 4. Decode

1. **LOST AT**: None in the main line. One sentence is hard to parse: "56 KiB for every token of the context, the tokens in the cache (the prompt plus the answer so far) (57,344 bytes; a KiB is ...)", with two parentheses in a row and the number derived only in section 5.
2. **UNEXPLAINED**: "56 KiB" (forward reference); the formula's "14.14 GB + context × 56 KiB", which mixes powers of 1,000 and 1,024 with no word on how they combine; "far past the 32,768 tokens this model reads by default" ("context window" comes only in section 5; "by default" suggests it can read more, and that is never said); "tensor cores" (aside, glossed); "speculative decoding" (forward reference, glossed in a clause, fine); "(as section 6 defines it)" for TPOT, which lesson 0 defined anyway.
3. **EXPLAIN BACK**: A decode step multiplies one token by every weight matrix: 14.14 GFLOP, which would take 0.064 ms of arithmetic, but it must read all 14.14 GB, 8.40 ms. So it is memory-bound: the read is 86% of the 9.73 ms step, the achieved rate is 1.45 TFLOP/s (0.66% of the card), and the remaining 1.31 ms is not split. Each step also reads the KV cache, 0.034 ms per 1,000 tokens of context, which matches the measured rise up to 32,000 tokens. For one user, more arithmetic does not help; faster memory, fewer bytes or more tokens per read do.
4. **QUESTIONS**:
   - "the remaining 1.31 ms is not split here": is that overhead the same kind as the toy's 6.2 ms (kernel launches), given that the desk uses CUDA graphs?
   - "at 16,384 tokens the measured rise is 0.2 ms above it, not explained here": then is the cache-read model trustworthy for planning at long contexts?
   - "decode is a read of the weights, plus a little": if the arithmetic is idle 99% of the time, can a second user's token ride along on the same read almost for free? (A forward reference to lesson 3 is given, which helps.)
5. **MISCONCEPTION**: that decode is slow because attention over a long context is expensive. The page shows the opposite for one user at the desk's lengths (the weights dominate), but the toy's section 2 result, where attention dominated at 8,192, points the other way.
6. **FOLLOW**: 4

---

## 5. KV cache size

1. **LOST AT** (main line): "the weights take 14.28 GiB". Every earlier section said the weights are 14.14 GB. A reader now has to work out whether GiB against GB explains the difference (it does not: 14.28 GiB is 15.3 GB) or whether the multiplied weights against all stored weights do, and the page says neither.
2. **UNEXPLAINED**: 14.28 GiB against 14.14 GB; "other memory outside PyTorch" ("non-torch memory"); "activations ... at peak" (glossed as working memory, fine); "0.16 GiB is left over" (why left over?); "3,696 blocks" (sources aside; blocks are never introduced); "the count lesson 4 ... uses" for the 300 users (why 768 tokens?); "Attention variants", "Long context" (other pages named as owners, fine); "the course plan" (aside).
3. **EXPLAIN BACK**: One token's cache is layers × 2 × KV heads × head size × bytes: 56 KiB for the 7B and 12 KiB for the 0.5B, which the toy's tensors confirm. It is small because of grouped-query attention: the 7B's 28 query heads share 4 key-value heads, and one per query head would cost 392 KiB. At start-up vLLM takes 90% of the card, subtracts the weights, activations, CUDA graphs and other memory, and gives the KV cache 12.63 GiB, 236,544 tokens shared by all users. So 64 users at 4,096 tokens do not fit (57 do), and the cache, not the weights, limits how many long conversations run at once.
4. **QUESTIONS**:
   - "vLLM decides the cache's room when it starts": why reserve all 12.63 GiB up front instead of allocating as conversations grow?
   - "without prefix caching (lesson 4) it is prefilled again from the start": section 3's run had prefix caching on. Does the desk already keep a conversation's cache between turns?
   - "64 users at 4,096 tokens each ... No: 57 such users fit": what does vLLM do with the 58th: refuse it, queue it, or evict someone?
5. **MISCONCEPTION**: that 236,544 tokens is per user, or that each user gets a fixed slice. Also that GQA is a serving switch (the page warns against it, which helps).
6. **FOLLOW**: 4

---

## 6. Latency metrics

1. **LOST AT** (main line, mild): "(lesson 3 traces them to steps that also read other users' prompts)". This reader does not yet know that one step can carry another user's prefill next to decode tokens, so why a pause appears at 64 users is a black box. The definitions themselves are clear.
2. **UNEXPLAINED**: "steps that also read other users' prompts"; "64 users on the desk ... in a closed loop" (lesson 0 defined closed loop, fine); "standard deviation" and "e2el" (aside, fine); subtracting the engine's means from the client's medians ("TTFT inside the engine 34.3 (mean)" against "TTFT 35.1 (median)"); "/metrics endpoint" (aside); "MLPerf ... conversational scenario", "interactive" (aside, glossed lightly).
3. **EXPLAIN BACK**: TTFT is the time from sending a request to its first token, E2E to its last, and TPOT is a request's time after the first token divided by its remaining tokens, so E2E = TTFT + (N − 1) × TPOT. ITL is every single gap between tokens, of all requests pooled. On the desk alone TTFT is the prefill plus about 2 ms, and TPOT is a decode step. For one user TPOT and ITL agree. At 64 users TPOT's p99 was 19.5 ms while ITL's was 132 ms, because averaging hides rare long pauses that a reader feels. A latency promise must name which metric and which statistic.
4. **QUESTIONS**:
   - "the desk: 35.1 + 255 × 9.73 = 2,516 ms, measured 2,516 ms": is this a check of anything, or true by definition? (With medians it is not strictly an identity, but the page does not say what it checks.)
   - "TPOT's median was 18.3 ms ... while ITL's median was 12.1 ms": why is the typical TPOT so much higher than the typical gap? Is it a few long pauses per request, and how many?
   - "Lesson 5 ... turns these into latency targets": which one should a chat product promise, TPOT or ITL, and at which percentile?
5. **MISCONCEPTION**: "TPOT is the average of the ITLs" (named and corrected by the page's own box). The next most likely is that the engine's TTFT and the client's TTFT are the same number.
6. **FOLLOW**: 4

---

## Summary (read as a check)

It matches the sections. The "What limits a pass" table is the clearest thing on the page: it is where the toy/desk split finally becomes explicit. The decode recipe "8.40 ms plus 0.034 ms per 1,000 tokens of cache, plus about 1.3 ms" is usable. It does not resolve the 14.14 GB against 14.28 GiB question.

---

## The three places most likely to make a newcomer give up

1. **The toy and the desk mixed in the opening and section 2.** The 117 ms against 14.3 ms (0.5B, plain PyTorch, overhead-bound) sits next to 9.73 ms (7B, vLLM, memory-bound). The reader cannot tell which machine a number is from, and the toy's 14.3 ms step is slower than the desk's much bigger model. Section 2 then adds a 6.2 ms fixed cost and 10.6 ms of attention that do not sum to 14.3, with no word on why.
2. **Section 2's code caption and the key-value heads.** "2 groups, its key-value heads", the head repetition and the tensor shapes arrive before GQA is defined. The explanation is split between an aside and a paragraph that may or may not be part of the aside.
3. **The weights' size in section 5.** It is "14.14 GB" for four sections and then "14.28 GiB" in the memory budget, with GB and GiB, and multiplied against stored weights, never reconciled. Mixed units in section 4's decode formula (GB plus KiB) set this up.

## The single change that would help most

Label every number with its machine, and make that a rule from the opening on. For example: "on the toy (the 0.5B in plain PyTorch, whose step is set by overhead, not by its 0.59 ms read), the token after 8,192 others took 117 ms without the store and 14.3 ms with it". Then add one sentence in section 2 saying that the toy's 14.3 ms is not comparable with the desk's 9.73 ms, and why. In the same pass, add one line reconciling 14.14 GB (the weights multiplied per token, without the input table) with 14.28 GiB (all stored weights, in powers of 1,024).
