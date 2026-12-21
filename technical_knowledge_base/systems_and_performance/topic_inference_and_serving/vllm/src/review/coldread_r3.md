# Cold read, lesson 6 (text_v3): Inside vLLM

Reader: ML engineer, PyTorch daily, knows the transformer; knows only what hw0 and inf0 to inf5 summaries say.

## Where we are / the puzzle / setup (before section 1)

1. LOST AT: none in the main line, though the puzzle's first paragraph is heavy: "over the steps with the batch full (the first repeat's 232 of 977 steps) the desk read only 13.9 prompts a second and finished 15.2 answers a second (section 7's aside says why the two differ)". "Repeat" is only defined in the setup paragraph after it, and two different rates for one run is a lot to hold before the lesson starts; it is deferred honestly, so not a stop.
2. UNEXPLAINED: "the first repeat" (defined one paragraph later); "numbers.json" and "the world's README, 'Kernels'" (named, fine as pointers); "FlashAttention 2" (explained only as "the attention code vLLM picks on this card"; enough for now); aside: "model_executor/models/registry.py L820" (a pointer, fine).
3. EXPLAIN BACK: The course's server, vLLM on one RTX 5090 serving the 7B, has so far been a box with settings. Two measurements don't fit that picture. The same requests give 16.3 answers a second from 256 closed-loop users but only about 14 to 15 a second when they arrive at random at 18 a second. And the first log-probability request after a start arrives about 85 ms late, which vLLM's TTFT metric does not see. The lesson opens the engine to explain both, measured with the setup given (512 prompt, 256 answer tokens, greedy, medians of 3 repeats).
4. QUESTIONS:
   - "Same work per request, same GPU, always busy: what does the engine do differently?" Lesson 5 already measured that a step holding a prompt costs 79 ms against 25 ms; is this lesson's answer something new, or the same fact explained? (The page says it finds "where in the engine that cost comes from", which helps.)
   - "each run with its own random prompts": why does this matter? (Presumably to keep the prefix cache from hitting; not said.)
5. MISCONCEPTION: that 13.9 and 15.2 are two measurements of the same thing, one of them wrong.
6. FOLLOW: 4

## 1 The process split

1. LOST AT: none in the main line. In the tensor-parallel aside: "the server has room for 702,464 tokens, against 236,544 on one card": three times the room from twice the cards; the reader can work it out (half the weights per card leaves much more cache room, and each card holds half of every token's keys and values) but has to stop and do it.
2. UNEXPLAINED: the thread counts "55" and "68" (why so many threads in a process whose point is to avoid Python's one-thread limit?); "28,924 MiB" (reader can relate it to 0.9 of 32 GiB, not stated); "copy of the model" in "one engine core per copy of the model" (data parallel only named in AT SCALE); AT SCALE: "keeps them stepping together" (why copies must step together is not said); "H200".
3. EXPLAIN BACK: vLLM runs as separate operating-system processes. The API server handles HTTP, the chat template, tokenizing and detokenizing, stop strings and streaming. The engine core runs the loop that schedules requests and runs the model, inside itself with one GPU, or through one worker process per GPU with more. They are split so the GPU never waits for Python work done for hundreds of users, since one Python process runs one thread of Python at a time. They exchange token ids over ZeroMQ sockets packed with msgpack, so the engine core never sees text; stop strings are checked in the API server, and that server can become the bottleneck (--api-server-count).
4. QUESTIONS:
   - "Inside the engine core, one thread receives messages and one sends them, each feeding a queue, so the loop itself never waits on a socket." The section just said a Python process runs one thread of Python at a time (the GIL); how do extra threads inside the engine core help, rather than steal time from the loop?
   - "the API server then tells the engine core to drop the request": until that message arrives, the engine keeps generating tokens past the stop string; how many are wasted, and does it matter?
   - "plus one coordinator when there are several copies (a process that balances requests across the copies and keeps them stepping together)": why would independent copies of a model need to step together?
5. MISCONCEPTION: that the API server process does no work worth mentioning, so it can never limit throughput (the page warns against it, but only in one sentence).
6. FOLLOW: 4

## 2 The engine loop

1. LOST AT: none.
2. UNEXPLAINED: "the same three calls" in "every step is the same three calls" (the step list shows schedule, run the model, sample, update, plus taking requests and sending outputs; which three? The sources list four calls: schedule, execute_model, sample_tokens, update_from_output); "GPU KV cache usage: 62.9%" (the reader assumes blocks held over all blocks; section 4 confirms later).
3. EXPLAIN BACK: The engine core's busy loop, each turn, drains new requests into the waiting queue, calls schedule() to choose which requests run and how many tokens each, makes sure each has cache blocks, runs one forward pass over all chosen tokens, samples a token for every request whose prompt is complete, and in update_from_output() appends tokens, checks end conditions and frees finished requests' blocks, then sends outputs. A real logged step held 5 requests' prompts (1,800 tokens, some of them pieces) and 248 decodes, filling the 2,048 budget, in 151.9 ms. There are no prefill or decode phases; each step holds whatever mix the scheduler chose. An engine is a scheduler wrapped around a model runner.
4. QUESTIONS:
   - "A request that arrives while a step runs waits for the next turn." With a 151.9 ms step, a newcomer can wait that long just to be seen; is that wait counted in vLLM's queue-time metric?
   - "iteration elapsed time: 151.89 ms": the 248 decoding users each waited 152 ms for this token, six times a normal step; is this the stutter of lesson 5, and is that the cost the lesson is about to explain?
5. MISCONCEPTION: that prompts and decodes are separate code paths in the engine, with the loop alternating between them (the page names it later in section 3).
6. FOLLOW: 4

## 3 The scheduler

1. LOST AT: main line, below the table: "The table looks reversed until steps are timed: random arrivals carry fewer prompts per mixed step, but more of their steps carry one". Reversed relative to what expectation? The reader does not know which direction the table "should" go, so has to guess what is being corrected.
2. UNEXPLAINED: "num_tokens_with_spec" and "draft tokens with speculative decoding" (forward reference to lesson 10, acceptable); why a decoding request with 700 tokens has only "699 computed" (that the newest sampled token has not yet been through the model is left for the reader to infer); "(L1540)"; "250 or more requests" as the window's rule (why 250, not 256?).
3. EXPLAIN BACK: The scheduler gives tokens to requests until the token budget (2,048), the request cap (256) or the free blocks stop it. Each request is two numbers, tokens computed and tokens it has, and the job is to close the gap; a new prompt needs all of it, a decoding request one, a prefix-cache hit starts partly computed. Running requests are served first in admission order, preempting the last-admitted if blocks run out; waiting requests are admitted in arrival order only if nobody was preempted, and admissions stop at the first one that does not fit. With the batch full, admissions follow finishes: the closed loop's equal-length answers finish and readmit in waves (17% of steps carry prompts, 3.42 prompts' worth each), while random arrivals stay staggered (51% of steps, 1.79 prompts' worth).
4. QUESTIONS:
   - "if there are not enough free blocks for it, admissions stop for this step and everyone behind it waits too": why not skip it and admit a smaller request behind it?
   - "With real traffic, whose answers vary in length, a closed loop's waves would blur after a few rounds" (aside): then is the closed loop's 16.3 a real ceiling, or an artefact of a benchmark where every answer is exactly 256 tokens?
   - "finishes and readmits in waves of about 3.42 prompts' worth a step (what the budget leaves after the decodes)": so the waves are capped by the budget; with a bigger budget, would the waves pack more and the closed loop get faster still?
5. MISCONCEPTION: that the closed loop is "better traffic" a server should aim for, rather than an artefact of identical answer lengths.
6. FOLLOW: 3

## 4 The KV cache manager

1. LOST AT: none. The allocate_slots cell is one long sentence ("names every block that this step will fill with tokens already known, before the step runs: a name depends only on the tokens...") and needs a second reading, but it explains itself.
2. UNEXPLAINED: none new. Small mismatch with lesson 4: the free queue is described as "the oldest handed out first", while lesson 4's summary said unnamed blocks go first, then the oldest.
3. EXPLAIN BACK: The KV cache manager is the part of the scheduler that owns the blocks of lesson 4, and only the scheduler calls it. When a waiting request is admitted, get_computed_blocks looks up its prompt's full blocks by name and takes any hits out of the free queue. For every request given tokens, allocate_slots hands out blocks from the front of the free queue and names the blocks this step will fill, before the step runs, since names depend only on the tokens; if there are too few blocks it says no. free returns a finished or preempted request's blocks to the back of the queue, still findable by name. On the desk the closed loop used a median of 64% of the 3,696 blocks and nobody was preempted.
4. QUESTIONS:
   - "a hit puts the found blocks in the request's table and takes them out of the free queue": what if the matching blocks belong to a request still running (not in the free queue at all)? Are they shared, and how does free know not to free a block another request still uses?
   - "names every block that this step will fill ... before the step runs": with async scheduling (section 8), what if the step's tokens are placeholders? Is a block holding a placeholder ever named?
5. MISCONCEPTION: that a freed block's contents are erased, so prefix caching only works across running requests.
6. FOLLOW: 4

## 5 The model runner (Model Runner V2)

1. LOST AT: none in the main line; slight snag at "apply the staged block-table writes" (what "staged" means is not said; the reader guesses "queued from the CPU, written on the GPU").
2. UNEXPLAINED: "staged block-table writes"; "attention backend's metadata" (the term "attention backend" is only explained by section 9's flag); "persistent batch" (aside, explained in passing); "the 28 layers" (count stated without having been given, though it can be guessed from lesson 5's formula).
3. EXPLAIN BACK: The model runner turns the scheduler's decision into GPU tensors, runs the forward pass and hands the scores to the sampler. Model Runner V2, the only runner for NVIDIA GPUs since v0.34.0, gives each request a fixed slot whose tokens, computed count and block table live in GPU tables, so each step the CPU sends only changes. Small Triton kernels build the token ids, positions and slot mapping (block id × 64 + offset) on the GPU, reading the last step's sampled tokens where they sit. Then it chooses how to launch, builds attention metadata, runs the 28 layers, samples, and copies tokens back without waiting. The point is that a 25.1 ms step cannot afford milliseconds of CPU rebuilding inputs.
4. QUESTIONS:
   - "if the CPU needed even a few milliseconds per step to rebuild every input from Python lists, the GPU would idle for that long each step": how many milliseconds did the old V1 runner actually take, and how many does MRV2 take? The claim has no number.
   - "the last step's sampled tokens are read where they already sit on the GPU": then why copy them back to the CPU at all? (Answer presumably: the API server needs them, and update needs them to check end tokens; not said here.)
5. MISCONCEPTION: that the GPU-side slot tables are a second scheduler that could disagree with the CPU's.
6. FOLLOW: 4

## 6 CUDA graphs

1. LOST AT: main line: "A piecewise graph records the parts between the attention layers and runs attention itself eagerly between them, so it works for any mix of prompts and next tokens." Why attention, and only attention, cannot be recorded for any mix is not said (the reader knows graphs need fixed shapes, and every step is padded to a recorded token count anyway; what about attention still varies?). Section 7 later gives part of the answer for full graphs ("recorded with one-token queries").
2. UNEXPLAINED: which "35 sizes" and "51 sizes" are captured (gaps between them, and so how much padding a step pays); "max_prefill_cudagraph_capture_tokens"; "B200" (glossed as data-centre Blackwell).
3. EXPLAIN BACK: A CUDA graph is a recorded sequence of GPU work replayed with one CPU call, recorded per batch size at start-up with each step padded up to the nearest size. A full graph records the whole pass and is used for next-token-only steps up to 256 requests; a piecewise graph leaves attention out and is used for other steps up to 512 tokens; anything bigger runs eager. On the desk graphs saved about 1.0 ms per token at 1 user (9%) and 1.6 ms per full step at 256 users, small because the 7B's steps are long and the CPU launches ahead while the GPU runs. Recording graphs for larger prompt-carrying steps, or none at all, changed those steps by under 1 ms.
4. QUESTIONS:
   - "with the overlap of section 8 the CPU launches the next step's kernels while the GPU runs the current one, so the GPU seldom waits": if the GPU seldom waits, what are the 1.0 ms that graphs still save at 1 user? Section 8 later puts the whole CPU share at about 0.37 ms per step, which makes the 1.0 ms harder, not easier, to explain.
   - Default 9.72 ms against piecewise only 9.70 ms at 1 user: why does vLLM bother with full graphs, if leaving attention out of the graph costs nothing measurable?
   - "on a B200 (data-centre Blackwell) vLLM captures them up to 8,192": why would a faster card want graphs for bigger prompt steps (presumably its steps are shorter, so launches matter more; that is said only for small models)?
5. MISCONCEPTION: that hw0's result (graphs cut a 0.5B step from 5.77 to 2.40 ms) carries over, so graphs are a big lever for the 7B on this card.
6. FOLLOW: 3

## 7 The mixed-step price

1. LOST AT: main line: "On the desk the extra grows with the cache the decoding requests hold: about -4.5 + 17.6 ms per 100,000 cached tokens". The definition says "over what its decodes and its prompt tokens cost on their own", but the main line never says how "on their own" is known: it is a fitted decode-only cost and a fitted per-token prompt cost, explained only in the closed aside. A reader takes the table on trust at this point.
2. UNEXPLAINED: "Triton attention" (first used here; Triton was defined as a language for kernels in section 5, but vLLM's Triton attention backend is introduced only in section 9); "3.9 ms per 100,000 cached tokens" for a decode-only step's cache read (where it comes from, measured or computed, is not said; lesson 1's summary gives 0.034 ms per 1,000 tokens, 3.4); "a = -0.1 ms" (aside); "a group of GPU threads" (the reader has SMs and lanes from hw0, not thread groups, but the meaning is clear); "(csrc/flash_attn/flash_api.cpp L647 to L653)" pointers, fine.
3. EXPLAIN BACK: A step that carries any prompt tokens beside decoding requests costs more than its decodes and its prompt tokens cost separately, and with FlashAttention 2 the extra grows with the cache the decoders hold, about 25 ms at this workload's fill, while Triton attention pays under about 2.5 ms. The reason is head packing: with every query one token, the 7 query heads that share a key-value head fit in one tile and read each request's cache once; one prompt in the step sets the shape of the single attention call and turns packing off for everyone, so each head reads the cache on its own. No CUDA graph helps, since piecewise graphs leave attention out and full graphs only cover one-token queries. Each request pays its decode share (about 25 ms over its life), its prompt (30 ms) and the price divided by the prompts sharing its step: 3.42 in the closed loop, 1.79 at random, 1 evenly spaced, giving 16.0, 14.5 and 12.5 requests a second, matching the measurements.
4. QUESTIONS:
   - "splitting decodes from prompts would take two calls, with graphs of their own": that sounds cheap next to a 24.6 ms price; why does vLLM not do it? Is it solved in another backend or engine?
   - "Requests that arrive together pay it together.": should a scheduler then hold arriving prompts back a few steps to group them, trading first-token time for throughput? Does vLLM do anything like that?
   - "At 18 a second the Triton server keeps up, so its 15.3 there is not a ceiling": if it keeps up with 18 a second, why does it answer only 15.3 a second? (Explained in the aside as the run's own length capping the rate; in the main line the column "18 a second: requests a second" mixes a ceiling with a run-length effect, and the default's 13.9 there is a whole-run number that only coincides with the intro's batch-full 13.9 prompts a second.)
   - "is about 4.5 more reads" against "up to 6 more reads": why not the full 6?
5. MISCONCEPTION: that the price is the prompt's own cost (its attention is slow), when it is the decoding requests' attention that slows down because the prompt shares their call.
6. FOLLOW: 3

## 8 Async scheduling

1. LOST AT: none.
2. UNEXPLAINED: "keeps at most two steps in flight" (why two, not more); figure caption: "GPU time per step 9.73 ms with the overlap, time between tokens 9.72 ms" (GPU time slightly longer than the interval between tokens; noise, but a careful reader stops on it).
3. EXPLAIN BACK: With async scheduling the engine core schedules step N+1 and hands it over while the GPU still runs step N, so the CPU's per-step work overlaps the GPU's instead of leaving a gap. Because step N's tokens do not exist yet, the scheduler counts a placeholder token for each running request and the model runner takes the real token from step N's output on the GPU. The cost: a request whose step-N token ends it gets one wasted token in step N+1; one that reaches max_tokens does not, since that is known ahead. On the desk turning it off made 1 user 4% slower and cut output 7% at 64 users and 5% at 256.
4. QUESTIONS:
   - "A request whose step-1 token is its end token (or a stop token) is only found to have ended when step 1's output is processed": what about a stop string, which section 1 said is checked in the API server, even later? How many wasted steps does that cost?
   - "at 64 users output fell ... (7% fewer), and at 256 users ... (5% fewer)": why does the overlap matter more at 64 users than at 256 or at 1?
5. MISCONCEPTION: that async scheduling runs two steps at once on the GPU (the page names and corrects it).
6. FOLLOW: 4

## 9 The knobs that matter

1. LOST AT: none.
2. UNEXPLAINED: "A100 and the GB10 ... are kept on the small defaults, L3027" (why an 80 GB A100 is kept small is not said); "unset means 1.0 in 0.35" (a reader from lesson 4 thought 0.9 was the default; the change is not explained); "FlashInfer" (glossed as another library); "-cc".
3. EXPLAIN BACK: About a dozen vLLM start-up flags decide this course's numbers, and their values depend on the card, so read them from the running server. The request cap and token budget are picked by GPU memory: 256 and 2,048 under 70 GiB, 1,024 and 8,192 at 70 GiB or more, 1,024 and 16,384 at 160 GiB or more. The table gives each knob's desk value, what it trades and where to check it (metrics, step log, start-up log). The default attention backend is not the fastest on the desk: FlashAttention 2 4,118 output tokens a second, FlashInfer 4,571, Triton 4,597, most of the gap being the mixed-step price.
4. QUESTIONS:
   - "every one of them has a default that depends on the card": block size 64 and prefix caching on look card-independent in the table; which ones really depend on the card?
   - "FlashInfer 4,571": does FlashInfer pay the mixed-step price or not? Section 7 only measured Triton.
   - "vLLM's choice is made for the many cards it supports": why would FlashAttention 2 be the better choice elsewhere when Triton beats it here at 1 user and at 256?
5. MISCONCEPTION: that switching to Triton is a free 12% everywhere.
6. FOLLOW: 4

## 10 Metrics that diagnose

1. LOST AT: main line: "The API server runs on one event loop, so those 79 ms likely delay every other stream once as well". "Event loop" is not explained anywhere in the reader's knowledge (it is not in the summaries); the reader has to know asyncio to see why one slow call delays every stream.
2. UNEXPLAINED: "event loop"; "SentencePiece-style tokenizers" (glossed in a clause, enough); "backend.to_str()"; "the chat route" (aside).
3. EXPLAIN BACK: vLLM publishes gauges (values now: running, waiting, cache use) and histograms (counts in buckets of TTFT, queue time, time between tokens) at /metrics, and with a flag logs every step's tokens, GPU time and cache use, the GPU time measured between two CUDA events. A slow server is read from the outside in: slow first tokens with fast steps means queueing; mid-stream stalls with the cache near full means preemption; bursty tokens means slow mixed steps; a delay the metrics miss is outside the engine core. The late first reply was the API server serialising the whole tokenizer once (79 ms) to learn its leading-space marker for log-probabilities, after vLLM's TTFT had already stamped the first token.
4. QUESTIONS:
   - "At 1 user the log's decode steps took a median of 9.73 ms, the same as the client's time per output token (9.72 ms): on the desk the log did not slow the server." The two numbers come from the same run with the log on, so their match says the log measures the step well, not that logging costs nothing; the claim needs a run without the flag (lesson 0's 9.73 ms?).
   - "the 7B's tokenizer has none": if the answer is "no marker", why must vLLM dump the whole tokenizer to find out, and is this fixed upstream?
5. MISCONCEPTION: that vLLM's TTFT histogram is what users experienced.
6. FOLLOW: 4

## 11 Kernels on new hardware

1. LOST AT: main line, the method: "Read the error for the layer it comes from (driver, compiler, linker)." The three layers just defined were the driver, the CUDA runtime library and the compiler; "linker" appears here (and "run-time linker" in the summary) without having been named as a layer, while "runtime" drops out.
2. UNEXPLAINED: "linker"; "major generation" (the reader infers that sm_80, sm_86 and sm_89 share a major number and sm_120 does not); why "CUDA 13.0's compiler" was used for the rebuild rather than 13.1 (the driver's version); "DeepGEMM"; "cuobjdump --list-elf"; "CUDA_HOME" (glossed).
3. EXPLAIN BACK: vLLM ships kernels compiled into machine code for particular compute capabilities, which does not run on a newer major generation, sometimes with PTX that the driver can compile at load time only if the driver is at least as new as the compiler that wrote it. On the desk the vLLM 0.35.0 wheel installed but its FlashAttention 2 and Marlin kernels shipped sm_80 code plus CUDA 13.2 PTX, which the CUDA 13.1 driver refused, so three kernel libraries were rebuilt for sm_120 with CUDA 13.0 after bypassing a GCC check; FlashInfer linked its run-time-compiled kernels to an old CUDA 11.5 runtime and failed until each engine got its own CUDA_HOME and a fresh kernel cache. The method: find which layer refused, compare what the library contains with what the machine has, then get a wheel for the card, rebuild, or use a backend that compiles on the machine, like Triton.
4. QUESTIONS:
   - "the driver (590.48, CUDA 13.1) must compile the PTX, and refuses PTX from a newer compiler": why not simply upgrade the driver, which seems the one-line fix, instead of a 17-minute rebuild?
   - "Shipped as sm_80 machine code plus PTX": why does the official wheel ship no sm_120 machine code for a consumer card that has been out for a while?
5. MISCONCEPTION: that "installed" means "supported" (the page names and corrects it).
6. FOLLOW: 4

## Summary for later

- Error: the puzzle table gives the late first reply's section as "9"; it is section 10.
- "every step is the same three calls" (section 2) and the summary's "take new requests, schedule(), run the model once, sample, update_from_output(), send" do not agree on how many calls a step is.
- The formulas and glossary match the sections; the core-idea list reads well as a recall.

## The three places most likely to make a newcomer give up

1. Section 7's opening: the price is defined against "what its decodes and its prompt tokens cost on their own", then given straight away as a fit line (-4.5 + 17.6 ms per 100,000 cached tokens) and a five-row table of medians, with the baseline (two fits) only in a long closed aside, and the "3.9 ms" decode read unexplained. The head-packing mechanism after it is clear; the numbers before it are where a reader stalls.
2. Section 3's table and the sentence "The table looks reversed until steps are timed": three rows of averages over windows, two kinds of count (requests versus prompts' worth), and a "reversed" whose expectation is never stated.
3. Section 6's explanation of why graphs save so little: "the CPU launches the next step's kernels while the GPU runs the current one, so the GPU seldom waits" leaves the measured 1.0 ms unexplained, and section 8's 0.37 ms CPU share makes it worse; plus full graphs buying nothing over piecewise (9.72 against 9.70) is never addressed.

## The single change that would help most

Open section 7's main line with one real mixed step from the step log, worked by hand: its decoding requests × 0.099 ms, plus its prompt tokens × 30.0 ÷ 512, against its measured GPU time, the difference being the price at its cached-token count. Say in one sentence that the decode-only and per-prompt-token costs come from fits over the logged steps, and where the 3.9 ms per 100,000 tokens comes from. The reader then sees what "the price" is before meeting the fit line and the table, and the rest of the section, mechanism and puzzle arithmetic, follows from it.
