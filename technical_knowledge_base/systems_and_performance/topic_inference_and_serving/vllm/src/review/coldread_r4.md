# Cold read, lesson 6 (text_v4)

Reader: ML engineer, knows only the summaries hw0, inf0 to inf5.

## Where we are, the puzzle, the setup (before section 1)

1. LOST AT (main line): "over the steps with the batch full (the first repeat's 232 of 977 steps) the desk read only 13.9 prompts a second and wrote 15.2 answers' worth of answer tokens a second (section 7's aside says why the two differ)." The puzzle's second ceiling is given as two different numbers, and why they differ is deferred to an aside at the end of section 7. I cannot tell which number to hold against the closed loop's 16.3, so the puzzle does not land cleanly. Lesson 5 gave "about 14"; the setup now uses 18 a second instead of lesson 5's rates, and the page does not say why.
2. UNEXPLAINED: "the first repeat" (what a repeat is, and that there are 3, is only in the closed aside); "answers' worth of answer tokens"; "Timings rough" (rough how?); "FlashAttention 2 (the attention code vLLM picks on this card)" (what makes it different from other attention code is left open until section 7); "GPU code rebuilt for this card" (explained in section 11); "Transformers backend" (aside, sufficient).
3. EXPLAIN BACK: The same 512 + 256 token requests reach a different ceiling depending on how they arrive: a closed loop of 256 users gets 16.3 requests a second, while random arrivals at 18 a second overload the desk and it handles only about 14 a second with the batch full. The work and the GPU are the same, so the difference has to come from what the engine does. A second puzzle: the first request asking for log-probabilities after a start was about 85 ms late, and vLLM's own TTFT did not see it. The lesson opens vLLM to find both causes, with every number from a stated setup (vLLM 0.35.0, FlashAttention 2, the 7B in bf16, per-step logging on).
4. QUESTIONS:
   - "the desk read only 13.9 prompts a second and wrote 15.2 answers' worth of answer tokens a second": in steady state, shouldn't prompts read and answers written be equal? Which one is the ceiling?
   - "256 users in a closed loop get 16.3 requests answered a second (a whole run, median of 3 ...)": a whole run includes filling and draining; is that comparable with a batch-full window of the random run?
   - "Requests arriving at random, 18 a second": why 18, when lesson 5 already found the Poisson ceiling at about 14?
5. MISCONCEPTION: That random arrivals are worse just because they are random (bunching and queueing, lesson 5's knee), not because of a per-step cost inside the engine.
6. FOLLOW: 3

## 1 The process split

1. LOST AT: None in the main line. Smallest snag: "one engine core per copy of the model" (main line): why would one server hold several copies of the model? Data parallelism appears only in the AT SCALE box.
2. UNEXPLAINED: "copy of the model" (in the main line); "shared memory" (resource_tracker row); "Threads 55 / 68" (why so many threads in processes said to run one Python thread at a time); in AT SCALE, "A + DP + N" and "data-parallel".
3. EXPLAIN BACK: vLLM runs as separate operating-system processes so that the GPU never waits on Python. The API server does HTTP, the chat template, tokenizing, detokenizing, stop strings and streaming; the engine core runs the scheduling loop and, with one GPU, the model; with several GPUs each GPU gets its own worker process. They exchange token ids over ZeroMQ sockets in msgpack, and the engine core's I/O threads feed queues so the loop never waits on a socket. Because the engine core sees only token ids, stop strings are checked in the API server, which can itself become the bottleneck at high rates (--api-server-count).
4. QUESTIONS:
   - "At high request rates the one API server process can become the bottleneck before the GPU does": at about what rate, and how would I see it? When there are several API servers, how are requests split among them?
   - "the memory the weights no longer need becomes cache room: ... 702,464 tokens, against 236,544 on one card" (aside): that is about 3 times, not 2; the aside's reason ("frees most of each card") is right but the arithmetic is not shown.
   - "A + DP + N processes (A API servers, one engine core per data-parallel copy of the model, one worker per GPU)": with one GPU that rule gives 3, but the desk runs 2. Is N zero with one GPU? The main line says "when there is more than one", the box does not.
5. MISCONCEPTION: That the engine core runs the model on its own thread in parallel with the loop (the multithreading paragraph can read that way), or that adding API servers raises GPU throughput in general.
6. FOLLOW: 4

## 2 The engine loop

1. LOST AT: None.
2. UNEXPLAINED: "busy loop" is named, fine; "iteration elapsed time" is equated with GPU time without saying how it is measured (section 10 does later); figure element "step 70 of the first repeat".
3. EXPLAIN BACK: The engine core runs an endless loop; each turn takes new requests off its input queue, schedules (which requests and how many tokens each), makes sure each scheduled token has cache space, runs one forward pass over all of them, samples a token for every request whose prompt is complete, updates requests (end token, stop ids, max_tokens, freeing blocks) and sends the new tokens to the API server. The real step 70 at 256 users held 5 requests' prompt pieces (1,800 tokens) and 248 next tokens, exactly the 2,048 budget, in 151.9 ms. There are no prefill and decode phases in the engine, only steps holding a mix the scheduler chose.
4. QUESTIONS:
   - "There is no prefill phase and no decode phase": lesson 1 taught prefill and decode; are they now only kinds of token work inside a step, or is the earlier picture wrong?
   - "For every request whose prompt is now complete, the sampler ... picks one token": a request whose prompt piece did not finish gets no token; are the scores at its last position computed and discarded, or never computed?
   - "A request that arrives while a step runs waits for the next turn": with 150 ms steps, is that wait part of the TTFT vLLM reports?
5. MISCONCEPTION: That a prompt is always read in one step and decode starts in the next (the step shows pieces, but a newcomer may keep the lesson-1 picture).
6. FOLLOW: 5

## 3 The scheduler

1. LOST AT (main line): "You might expect the run with more prompts per mixed step to read more prompts a second; it is the closed loop that does better". The closed loop IS the run with more prompts per mixed step (3.42 against 1.79), so the expectation and the result agree and there is no surprise; the sentence probably means "the run with more mixed steps" (random arrivals, 51%). I had to reread the table to guess.
2. UNEXPLAINED: "num_tokens_with_spec", "draft tokens with speculative decoding" (pointer to lesson 10, acceptable); "(L1540)"; "waves" (defined only in the aside); "Prompts' worth" (defined in the table row, fine); figure: "around the moment the first newcomer joined a full batch (40 before it)".
3. EXPLAIN BACK: Each request is just two counts, tokens it has and tokens already in the cache, and the scheduler closes the gap within the token budget, the request cap and the free blocks. Running requests go first in admission order (preempting the last admitted if blocks run out); waiting requests are then admitted in arrival order, cut to the remaining budget, only if no one was preempted this step, and admission stops at the first one that does not get blocks. Under load admissions follow finishes: the closed loop, with identical answer lengths, readmits in waves, so its prompt-carrying steps are fewer (17%) but fuller (3.42 prompts' worth), while random arrivals put fewer prompts (1.79) into more steps (51%).
4. QUESTIONS:
   - "here each user sends only 2 requests (512 ÷ 256), so the run never gets that far" (aside): then the closed loop's 16.3 is two waves plus filling and draining, not a steady state; is it a fair ceiling to compare with?
   - "if there are not enough free blocks for it, admissions stop for this step and everyone behind it waits too": why not skip to a smaller request that would fit? Is head-of-line blocking deliberate?
   - "Running requests first, in the order they were admitted": is there any other policy (priority, shortest first) available in vLLM, or is this fixed?
5. MISCONCEPTION: That the closed loop's waves are something to aim for in real traffic (the page warns against it, but only in one clause), or that "requests with prompt tokens" and "prompts' worth" count the same thing.
6. FOLLOW: 3

## 4 The KV cache manager

1. LOST AT: None.
2. UNEXPLAINED: "names every block that this step will fill with tokens already known" (does "fill" mean fully fill? a partly filled last block is not named, presumably, but not said); "median of 64%" vs "at most 3,072 blocks" (fine).
3. EXPLAIN BACK: The KV cache manager is the scheduler's part that owns the blocks of lesson 4; only the scheduler calls it, and the model runner just writes where the block tables point. At admission get_computed_blocks finds prompt blocks by name in the prefix cache; for every request given tokens allocate_slots takes blocks from the front of the free queue and names blocks this step will fill, before the step runs, since names depend only on tokens; free returns a finished or preempted request's blocks, unnamed to the front, named to the back where they stay findable. On the desk 256 requests of 768 tokens need at most 3,072 of 3,696 blocks, so no preemption happened.
4. QUESTIONS:
   - "names every block that this step will fill ... before the step runs": what if the step fails, or the request is preempted before its keys and values are written; could another request find a named block holding nothing?
   - "In the closed loop of 256 users ... nobody was preempted in these runs": with random 512-token prompts, did the prefix cache ever hit? Does a lookup on every admission cost anything when it never hits?
5. MISCONCEPTION: That a freed block is erased immediately (it stays findable at the back of the queue), or that the model runner allocates memory during the step (the page warns against this).
6. FOLLOW: 5

## 5 The model runner (Model Runner V2)

1. LOST AT: None in the main line; a small stop at "apply the staged block-table writes" (what is staged, and why staged?).
2. UNEXPLAINED: "staged block-table writes"; "attention backend's metadata" ("backend" as a vLLM choice is first defined in section 9); "slot" used twice for different things: a request's fixed row, and the "slot mapping" (a token's cache position); "persistent batch" (aside).
3. EXPLAIN BACK: The model runner turns the scheduler's decision into GPU tensors, runs the forward pass and hands the scores to the sampler. Model Runner V2, the only runner for NVIDIA GPUs since v0.34.0, keeps each request in a fixed slot of GPU-side tables (its tokens, computed count, block table), so the CPU sends only changes each step, and small Triton kernels build token ids, positions and the slot mapping on the GPU. Each step it updates slots, chooses how to launch (section 6), prepares inputs and attention metadata, runs the 28 layers, samples and copies tokens back without waiting. The point is to keep the CPU's per-step work far below a 25 ms GPU step.
4. QUESTIONS:
   - "Each request gets a fixed slot (a row number) when it arrives": when it arrives or when it is admitted? How many slots are there, max_num_seqs? Does a waiting request hold one?
   - "if the CPU needed even a few milliseconds per step to rebuild every input from Python lists, the GPU would idle": did the old V1 runner actually take milliseconds? No number is given for the gain.
5. MISCONCEPTION: That a request's "slot" is a reserved piece of cache memory (lesson 3's toy slots did reserve a fixed length; here a slot is a row in a table and cache comes in blocks).
6. FOLLOW: 4

## 6 CUDA graphs

1. LOST AT (main line, mild): "A full graph records the whole forward pass, attention included." The next sentence says attention is left out of piecewise graphs because its work changes every step with each request's length and cache, so how can a full graph contain attention at all? The page never says what makes decode-only attention recordable (fixed one-token queries, lengths passed as data?).
2. UNEXPLAINED: "35 sizes captured, 1 to 256" (which sizes?); "B200 (data-centre Blackwell)" ("Blackwell" not defined); "max_prefill_cudagraph_capture_tokens"; "FULL_AND_PIECEWISE"; "(about 0.36 ms)" in the aside, a number from section 8 not met yet.
3. EXPLAIN BACK: A CUDA graph records a step's GPU work for a fixed shape and replays it with one CPU call; vLLM captures one per batch size at start-up and pads each step up to a recorded size. A full graph holds the whole pass and serves steps of next tokens only (up to 256 requests); a piecewise graph leaves attention out and serves any other step up to 512 tokens; larger steps run eager. On the desk graphs saved about 1.0 ms per token at 1 user (9%) and 1.6 ms per full step at 256 users, small because 10 to 25 ms steps dwarf the CPU's launches; capturing prompt steps up to 2,048 tokens or none changed prompt steps by about 1 ms.
4. QUESTIONS:
   - "A full graph records the whole forward pass, attention included": how does a recorded attention kernel cope with lengths that change every step?
   - "on a B200 (data-centre Blackwell) vLLM captures them up to 8,192" and the AT SCALE box's "without giving a reason": does that mean graphs matter much more on a B200, and how much would they save there?
   - "Graphs saved about 1.0 ms per token at 1 user (9%)": the hardware course's CUDA graph cut the 0.5B step from 5.77 to 2.40 ms; the aside says why the 7B gains so little, but is it the overlap (section 8) or the bigger step that matters more?
5. MISCONCEPTION: That a piecewise graph is a cheaper, partial version used only to save capture memory (rather than the only kind that fits mixed steps), or that eager means "slow everywhere" (here 9%).
6. FOLLOW: 4

## 7 The mixed-step price

1. LOST AT (main line): "a simpler fit over the steps with the batch near full ... plus 24.6 ms once if the step carries any prompt". The previous paragraph and table just said the price grows with the cache, from about 0 to 25.6 ms; now it is a constant. That 24.6 ms is the line's value at the full batch's cache fill (about 169,000 tokens, 25.1 ms) is said only in the closing aside. The following sentence ("Its 3.42 and 1.79 below ... the model's own mixed steps give 3.44 and 1.88 (aside)") refers to a table not yet shown and adds two more near-duplicate numbers. Second stop, in the head-packing paragraph: "When every request in the call has one query token, the 7 heads' queries fit in one tile": the tile's size is never given, so I must guess why 7 rows fit with one token and not with a prompt.
2. UNEXPLAINED: "Triton attention" as an alternative backend (first met here; backends are defined in section 9); "about -4.5 + 17.6 ms per 100,000 cached tokens" (why a negative intercept, why zero near 25,000); "0.099 ms" per decoding request (lesson 0 gave 0.064 ms of arithmetic per decode token; where is the rest?); "30.0 ms" per 512 prompt tokens against 32.8 or 33.1 alone (aside covers it only partly); "FlashAttention 3 and 4"; "csrc ... flash_api.cpp"; the two different "13.9" values (prompts read in the batch-full window, and whole-run requests a second in the settings table).
3. EXPLAIN BACK: A step that carries any prompt tokens beside a full decoding batch costs extra GPU time beyond its decodes and its prompt, about 22.9 ms on the worked step, growing with the cache the decoding requests hold. The cause shown in the source: FlashAttention 2 packs the 7 query heads that share a key-value head into one tile only when every request in the attention call has one query token, so each request's cache is read once for all 7; vLLM makes one call per layer for all requests, so one prompt turns packing off and the decodes' caches are read several more times (about 4.5 extra reads measured). No CUDA graph changes it, while Triton attention barely pays it (1.6 ms) and raises the closed loop to 17.7 a second. Per request the GPU pays a full decode step's share, its prompt and the price divided by the prompts sharing its step, so 3.42 prompts per mixed step (closed loop) give 16.0 a second, 1.79 (random) give 14.5, and one per step (evenly spaced) 12.5, matching lesson 5's 12.7.
4. QUESTIONS:
   - "the source gives no reason for not splitting decodes from prompts into two calls": if the split would remove most of a 25 ms cost, why has vLLM not done it? Is the price a known issue?
   - "(FlashAttention 3 and 4 pack differently ...)": does an H100 or B200 running FlashAttention 3 or 4 pay this price at all, or is this an RTX 5090 problem?
   - "Holding prompts back so that they enter in groups would cut each one's share but delay its first token": how much delay would grouping four cost against the 25 ms it saves, and does any engine do it?
   - "Near a full batch a decoding request costs about 0.099 ms": why more than lesson 0's 0.064 ms of arithmetic per decode token?
5. MISCONCEPTION: That the prompt's own attention is slow (the page corrects it in one sentence), or that the price is a fixed 24.6 ms on any server, rather than a value that grows with the cached context and depends on the attention kernel.
6. FOLLOW: 3

## 8 Async scheduling

1. LOST AT: None.
2. UNEXPLAINED: "keeps at most two steps in flight" (why two?); figure: "GPU time per step 9.73 ms ... time between tokens 9.72 ms" (the gap shorter than the step, unexplained; probably noise).
3. EXPLAIN BACK: Async scheduling lets the engine core schedule step N+1 while the GPU runs step N, so the CPU's work no longer sits between steps. Because step N's tokens do not exist yet, each running request is counted with a placeholder token, and the model runner reads the real token from step N's output on the GPU. The cost: a request that ends with an end or stop token in step N gets one wasted token in step N+1; a max_tokens stop is foreseen. On the desk turning it off cost 4% at 1 user, 7% of output at 64 users and 5% at 256.
4. QUESTIONS:
   - "at 64 users output fell from 3,203 to 2,981 tokens a second (7% fewer), and at 256 users ... (5% fewer)": why is the loss largest at 64 users?
   - "A request whose step-1 token is its end token (or a stop token) is only found to have ended when step 1's output is processed": stop strings are checked in the API server (section 1), later still; how many wasted tokens does a stop string cost?
5. MISCONCEPTION: That two steps run on the GPU at once (corrected on the page), or that async removes the CPU's cost entirely (it hides it only while the CPU is shorter than a step).
6. FOLLOW: 5

## 9 The knobs that matter

1. LOST AT: None in the main line; a small stop at "0.9 (pinned; unset means 1.0 in 0.35)": does unset really let vLLM take the whole card, leaving nothing for anything else?
2. UNEXPLAINED: "the A100 and the GB10 ... are kept on the small defaults" (why, when an 80 GB A100 is over 70 GiB?); "FlashInfer" (named only); "activations"; "lesson 8" (fp8 KV cache; the inf4 term table gives the meaning, fine).
3. EXPLAIN BACK: About a dozen start-up flags set this course's numbers: the request cap, the token budget, the memory share, the maximum length, prefix caching, chunked prefill, block size, graphs, async scheduling, the attention backend, the cache's number type and tensor parallelism. Their defaults depend on the card (256 and 2,048 under 70 GiB, 1,024 and 8,192 or 16,384 above), so the same command is a different engine on another card, and each value should be read from the running server's log or metrics. vLLM's default backend, FlashAttention 2, was not the fastest here: Triton gave about 12% more output at 256 users, mostly by avoiding section 7's price.
4. QUESTIONS:
   - "FlashInfer 4,571; Triton 4,597": does FlashInfer pay the mixed-step price? Its gain is almost Triton's but the page explains only Triton's.
   - "Triton 4,597, about 12% more": section 7's table shows Triton's closed loop at 17.7 against 16.3 requests a second, about 9%; why do the two gains differ?
   - "vLLM's choice is made for the many cards it supports": so should I switch to Triton on the desk for the rest of the course, and why doesn't the course?
5. MISCONCEPTION: That Triton attention is simply better and should always replace FlashAttention 2 (the page says measure per card, but only in one sentence).
6. FOLLOW: 4

## 10 Metrics that diagnose

1. LOST AT: None in the main line.
2. UNEXPLAINED: "SentencePiece-style tokenizers" (glossed in a clause, enough); "▁"; "backend.to_str()"; "event loop" (glossed); the 79 ms timed alone against the 83 to 89 ms extra (the remaining 4 to 10 ms is not accounted for).
3. EXPLAIN BACK: vLLM publishes gauges (values now: running, waiting, cache use) and histograms (TTFT, queue time, time between tokens) at /metrics, plus an optional per-step log whose GPU time is measured between two CUDA events and did not slow the desk. A slow server is read from the outside in: slow first tokens with fast steps mean queueing; mid-stream stalls mean preemption; bursts with long gaps mean slow mixed steps; a delay the client sees and the metrics do not lies outside the engine core. The 85 ms late first log-probability reply was the API server dumping the tokenizer to JSON once (79 ms) to find its leading-space marker, after vLLM's TTFT had already stamped the first token.
4. QUESTIONS:
   - "so those 79 ms likely delay every other stream once as well; not measured": in production, after a restart under load, would every user see an 80 ms hiccup?
   - "the extra time always went to the first log-probability request": why does the API server find the marker lazily rather than at start-up? Is it a bug to report?
5. MISCONCEPTION: That vLLM's TTFT is what the user waited (corrected), or that the 85 ms is paid by every log-probability request (it is paid once per start).
6. FOLLOW: 4

## 11 Kernels on new hardware

1. LOST AT: None in the main line; a small stop at "with CUDA 13.0's compiler for sm_120 only": why 13.0, when the driver supports 13.1? Does machine code, unlike PTX, also need a driver at least as new as its compiler?
2. UNEXPLAINED: "DeepGEMM"; "the linker" appears only in the method paragraph; "Whether the kernel is fast on sm_120 is another question" (self-check: why might PTX-compiled code be slower?).
3. EXPLAIN BACK: GPU kernels are shipped as machine code for given compute capabilities, which does not run on a newer major generation, and optionally as PTX, which the driver compiles at load time only if the driver is at least as new as the compiler that wrote it. On the desk vLLM 0.35.0 installed fine but its FlashAttention 2 and Marlin kernels shipped sm_80 code plus CUDA 13.2 PTX that the 13.1 driver refused; rebuilding three kernel libraries for sm_120 with CUDA 13.0 fixed it (after relaxing a GCC check), and FlashInfer failed because it linked an old CUDA 11.5 runtime until each engine got its own CUDA_HOME and a fresh kernel cache. The method: find which layer refused, compare what the library contains with what the machine has, then pick a matching wheel, a rebuild, or a backend that compiles on the machine, like Triton.
4. QUESTIONS:
   - "Rebuild ... with CUDA 13.0's compiler": what rule decides which compiler version machine code needs relative to the driver?
   - "Data-centre images avoid this by pinning the driver, the CUDA release and the engine's wheel together": do H100 fleets ever meet this, since the wheels ship sm_90 machine code?
5. MISCONCEPTION: That the CUDA version nvidia-smi prints is the CUDA installed for programs (the page separates driver, runtime and compiler, but quickly), or that PTX makes a kernel run on any GPU.
6. FOLLOW: 4

## Summary for later

Consistent with the sections; no new terms. "55 and 68 threads" is trivia in a core-idea line. The formula "30.0 per 512 prompt tokens + a mixed-step price ... about 17.6 ms per 100,000 cached tokens ... above about 25,000 (about 25 here)" finally states clearly what section 7's main line left implicit.

## The three places most likely to make a newcomer give up

1. Section 7, from "The step model" to the head-packing paragraph: two fits with different price figures (a growing line, then a constant 24.6 ms), near-duplicate counts (3.42/3.44, 1.79/1.88), two different 13.9s, and a tile-level kernel argument with no tile size, all in the main line.
2. The opening puzzle's random-arrival ceiling: two numbers (13.9 prompts read, 15.2 answers' worth written) whose difference is explained only in section 7's last aside, so I start the lesson unsure what is being explained, and end it holding a calculated 14.5 against two measurements.
3. Section 3's paragraph after the table: window definitions, waves, the two-pieces rule and the garbled "You might expect the run with more prompts per mixed step ..." sentence, which states no real surprise.

## The single change that would help most

In section 7's main line, say once that the 24.6 ms is the price line at the full batch's cache fill (about 169,000 cached tokens), and give random arrivals one measured number to compare with the calculated 14.5 (both in the puzzle and in the closing table). Move the 13.9 against 15.2 split, the 3.44/1.88 recount and the whole-run 13.9 into the aside. The lesson's central argument is sound and its numbers check out by hand (25.3 + 30.0 + 24.6 ÷ 3.42 = 62.5 ms, 16.0 a second); it is only the extra bookkeeping in the main line that hides it.
