# Cold read, lesson 6 (text_v5): a newcomer with hw0 and inf0 to inf5 only

## Where we are (opening, the puzzle, setup)

1. LOST AT (main line): "Requests arriving at random, 18 a second on average (more than the desk serves, so a queue builds and the batch fills), get 15.2 answered a second over the steps with the batch full (answer tokens ÷ 256, the first repeat)." The two numbers being compared are measured differently: 16.3 is a whole run, median of 3, counted as requests; 15.2 is one repeat, a window of steps, counted as answer tokens ÷ 256. The next sentence then says lesson 5 put the random ceiling at "about 14", so I cannot tell whether the gap is 16.3 against 15.2 or against 14, or whether part of it is the measuring. The reconciliation (13.9 whole run, 15.2 window, the model's 14.5 between them) sits only in a closed aside in section 7.
2. UNEXPLAINED: "15.2 s of summed GPU time" (figure caption); "answer tokens ÷ 256" as a rate of requests; "FlashAttention 2 (the attention code vLLM picks on this card)": I know attention, but not what makes this a separate "code" or why an engine would choose between several; "the world's README, 'Kernels'" (aside); "end of answer ignored" is fine from lesson 5.
3. EXPLAIN BACK: The course's server is the 7B in bf16 on vLLM 0.35.0 on one RTX 5090, with a cap of 256 requests and 2,048 tokens per step. The same requests give 16.3 answered a second from a closed loop of 256 users and 15.2 from random arrivals at 18 a second, on the same always-busy GPU. Separately, after a fresh start the first request that asks for log-probabilities arrives about 85 ms late, and vLLM's own TTFT does not see it. The lesson opens the engine to explain both.
4. QUESTIONS:
   - "lesson 3's run of the same loop, with 1,024 requests, gave 16.1": is a 1 to 2% difference between runs noise? If so, how big must a gap be before it counts?
   - "arrived about 85 ms late, and vLLM's own time-to-first-token metric did not see the delay": lesson 5's summary already says "the first request after a start paid about 85 ms that vLLM's own metric missed". Is this the same 85 ms? Lesson 5 said the first request; this says the first request that asks for log-probabilities.
   - "Same work per request, same GPU, always busy: what does the engine do differently?": if the random run is over capacity, is its batch as full as the closed loop's for the whole window?
5. MISCONCEPTION: That random arrivals are slower because the server idles between arrivals. The page says "always busy", but the reader has not yet seen why a busy GPU could do less.
6. FOLLOW: 3

## 1 The process split

1. LOST AT: None in the main line. Nearest stumble: "With --tensor-parallel-size 2 ... each holding 28,864 MiB on its own card, about what the one card held." Half the weights but the same memory is surprising; the reason is only in the aside, which explains it well.
2. UNEXPLAINED: the thread counts "55" and "68" (why does an HTTP front end have 55 threads? the second gets "likely, idle pools", the first gets nothing); "--api-server-count" (aside); in AT SCALE, "data-parallel copy" is glossed as a copy of the model, which is enough, but "keeps them stepping together" is not explained (why must copies step together?).
3. EXPLAIN BACK: vLLM runs as separate OS processes so that the Python loop feeding the GPU never waits on HTTP, JSON or detokenization (Python runs one thread of Python at a time). The API server does HTTP, the chat template, tokens to text and back, stop strings and streaming. The engine core runs the scheduling loop, and with one GPU it runs the model too; with N > 1 GPUs there is one worker per GPU. The processes exchange token ids and settings over ZeroMQ sockets, packed with msgpack, and two threads in the engine core handle those messages so the loop never blocks on a socket.
4. QUESTIONS:
   - "an engine core with no GPU memory of its own, and two workers": how does the engine core hand each step to the workers, and do the two workers talk to each other (all-reduce, which hw0 measured at 13.2 GB/s between these two GPUs)? The figure says ZeroMQ arrows; is that also the path for every step's inputs?
   - "At high request rates the one API server process can become the bottleneck before the GPU does": at roughly what rate, and how would I see it in the metrics of section 10?
   - "the model's layers split across both cards, so each holds half of every weight matrix": is the split by layers or within each matrix? The two halves of the sentence read differently.
5. MISCONCEPTION: From "the model's layers split across both cards", that tensor parallel puts layers 1 to 14 on one card and 15 to 28 on the other.
6. FOLLOW: 4

## 2 The engine loop

1. LOST AT: None in the main line. "The batch was still filling: 5 + 248 = 253 of the 256 users" at step 70 made me stop to check why filling takes about 70 steps; the arithmetic works (256 × 512 prompt tokens ÷ about 1,800 a step), but the page does not say so.
2. UNEXPLAINED: "151.89 ms" is not set against anything here. A decode-only step is about 25 ms (lesson 3) and 1,800 prompt tokens about 105 ms (lesson 1's 0.059 ms a token), which leaves about 20 ms unexplained until section 7. "run_busy_loop", "_process_input_queue" (sources only, fine).
3. EXPLAIN BACK: The engine core loops forever. Each turn it drains new requests into the scheduler's waiting queue, schedules (running requests first, then waiting prompts or pieces of them within the budget), makes sure every scheduled token has a cache block, runs one forward pass over all the chosen tokens, samples a token for each request whose prompt is complete, appends tokens and frees the blocks of finished requests, and sends the new tokens to the API server. There are no prefill and decode phases, only steps holding whatever mix the scheduler chose.
4. QUESTIONS:
   - "the GPU spent 151.9 ms on it": what does that time break down into? Its decodes and its prompt tokens add up to only about 130 ms by earlier lessons' rates.
   - "Send outputs. The step's new tokens go to the output thread": does the loop wait for the GPU to finish before it can do Update and Send? (Answered in section 8, but nothing here says to hold the thought.)
   - "A request that arrives while a step runs waits for the next turn": at 151.9 ms a step, is that wait part of lesson 5's queueing delay or of TTFT's front end?
5. MISCONCEPTION: That "no prefill phase and no decode phase" means prompt tokens and next tokens now cost the same in a step. Section 7 shows that mixing them is exactly where the cost is.
6. FOLLOW: 4

## 3 The scheduler

1. LOST AT (main line): "it is the closed loop, with fewer mixed steps, that does better, because each of its mixed steps carries more prompts and pays the price once for all of them (section 7 measures the price)." "The price" has not been defined. I have to take on faith that a mixed step pays a fixed extra cost, and that is the whole point of the paragraph.
2. UNEXPLAINED: "num_tokens_with_spec", "draft tokens with speculative decoding, lesson 10" (labelled as a later lesson, but a term); "(L1540)" with no file named in the main line; "the price"; "32.8 ms" for the 1-user prompt step, where lessons 0 and 1 said 33.1 ms and the page says these are "what lesson 1 measured". The table's three rows are defined, but "Requests with prompt tokens in such a step, on average" against "Prompts' worth" only makes sense after the aside explains that a piece counts as a request.
3. EXPLAIN BACK: Each request is two numbers, tokens it has and tokens already computed, and the scheduler closes that gap for as many requests as it can each step. Running requests go first, in the order they were admitted. If one needs a block and none is free, the newest is preempted. Waiting requests are then admitted in arrival order, only if nobody was preempted, while fewer than 256 run and budget is left, and admissions stop at the first request without enough blocks. Under load, admissions follow finishes: the closed loop's identical answer lengths make it finish and readmit in waves (17% of steps carry prompts, 3.42 prompts' worth each), while random arrivals stay staggered (51%, 1.79 each).
4. QUESTIONS:
   - "admissions stop for this step and everyone behind it waits too": why not skip to a smaller waiting request that would fit? Is that head-of-line blocking deliberate?
   - "17% ... 3.42": 0.17 × 3.42 is about 0.58 prompts read per step. With a full batch of 256 and 256-token answers, about one request should finish, and one be admitted, per step. Is the closed loop's window mostly the second wave decoding with nobody left to admit (each user sends only 2 requests)? If so, are the two columns comparable?
   - "Under load a waiting request is admitted only when a running one finishes": is that because of the 256 cap, the blocks, or both?
5. MISCONCEPTION: That more mixed steps means more prompt work done, so the random run "should" finish more requests. The page flags this expectation, but it gives the reason only as "the price".
6. FOLLOW: 3

## 4 The KV cache manager

1. LOST AT: None in the main line.
2. UNEXPLAINED: "block names (a hash of the block's tokens ...)": lesson 4 said a name is a hash of the previous name and the block's 64 tokens (a chain). Is the chain dropped here, or simplified? "names every block that this step will fill with tokens already known": what is a token "not already known"? Presumably async placeholders (section 8), not yet introduced.
3. EXPLAIN BACK: The KV cache manager belongs to the scheduler and owns lesson 4's blocks; the model runner only receives block tables and writes where they point. Three calls touch blocks. get_computed_blocks finds a new prompt's full blocks by name when the request is admitted. allocate_slots hands out free blocks for every scheduled token, and names the blocks the step will fill, before the step runs. free returns a finished or preempted request's blocks to the free queue: unnamed to the front, named to the back, still findable. On the desk, 256 requests of 768 tokens need at most 3,072 of 3,696 blocks, so nothing was preempted.
4. QUESTIONS:
   - "free: Returns its blocks to the free queue": if a prefix block is shared by several running requests (lesson 4), does freeing one request put the shared block on the free queue while others still read it? Some kind of count must exist, but the page does not say.
   - "names every block that this step will fill with tokens already known, before the step runs": with async scheduling, a decode's token is a placeholder when the step is scheduled. When is that block named?
   - "nobody was preempted in these runs": would random arrivals with varied answer lengths change that on the desk?
5. MISCONCEPTION: That freeing a finished request can erase blocks another running request is still using through a shared prefix.
6. FOLLOW: 4

## 5 The model runner (Model Runner V2)

1. LOST AT: None in the main line; "apply the staged block-table writes" is the closest ("staged" is not explained).
2. UNEXPLAINED: "staged block-table writes"; "attention backend's metadata" (the word "backend" was used in the setup for the Transformers backend, a different thing); "copy them back to the CPU without waiting for the copy" (how a copy can be started without waiting is not explained; hw0 did not cover asynchronous copies); "slot mapping" is defined, but lesson 3 used "slot" for a request's row, and here "row" is the request and "slot" is a token's cache position.
3. EXPLAIN BACK: The model runner turns the scheduler's decision into GPU tensors, runs the forward pass and samples. MRV2, the only NVIDIA runner since v0.34.0, gives each request a fixed row in GPU-resident tables (its tokens, computed count and block table). Each step the CPU sends only what changed. Small Triton kernels then build each token's id, position and cache slot on the GPU, and last step's sampled tokens are read where they already are. The aim is to keep per-step CPU work tiny, since a full decode step on the desk is only about 25 ms.
4. QUESTIONS:
   - "built so that the CPU does as little as possible per step": how much CPU time per step did the old runner take against MRV2? Section 8 gives about 0.36 ms hidden for MRV2, but there is no comparison.
   - "Each request gets a fixed row ... when it arrives": how many rows are there, max_num_seqs? What happens to a preempted request's row?
   - "Sample ... apply each request's sampling settings (lesson 2)": does the sampler run per request on the CPU or batched on the GPU? Lesson 2 said under 1% of a step, but for one request.
5. MISCONCEPTION: Reading "row" and "slot" with lesson 3's meanings: that a row is a fixed-length slot of the cache, so reserved-length waste comes back.
6. FOLLOW: 4

## 6 CUDA graphs

1. LOST AT (main line): "Graphs for every step that carries a prompt, or none at all, change those steps by about 1 ms; what such steps cost, and why, is section 7." I could not tell what experiment this sentence reports. "Graphs for every step that carries a prompt" is the wide-capture setting, which is introduced only in section 7's aside table.
2. UNEXPLAINED: "35 sizes captured, 1 to 256" and "51 sizes" (why those counts, and how much does padding to the next size waste?); "max_prefill_cudagraph_capture_tokens"; "on a B200 (a data-centre GPU of Blackwell, the same NVIDIA generation as the RTX 5090)", which section 11 contradicts: B200 is sm_100 and the 5090 sm_120, different major numbers, whose machine code does not run across; "capture: 3 s, 0.37 GiB" (taken from the cache room?).
3. EXPLAIN BACK: A CUDA graph replays a recorded sequence of kernel launches with one CPU call, but only for fixed shapes. So vLLM captures one per batch size at start-up and pads each step up to the nearest size. A full graph includes attention and fits only steps where every request has one new token (up to 256). A piecewise graph leaves attention to run eagerly between graphed pieces, so it fits any mix up to 512 tokens; larger steps run eager. On the desk, graphs saved about 1.0 ms a token at 1 user (9%) and 1.6 ms per full step at 256 users, because the 7B's 10 to 25 ms steps make launch costs a small share.
4. QUESTIONS:
   - "Graphs saved about 1.0 ms per token at 1 user (9%)": hw0 cut the 0.5B's step from 5.77 to 2.40 ms with a graph. Is the difference only step length, or does the 7B also launch fewer kernels per millisecond of work? (The aside says kernels were not counted.)
   - "the code gives no reason for the difference": does capturing up to 8,192 tokens cost much memory that would otherwise be cache room?
   - "pads each step up to the nearest recorded size": does a step of 200 requests padded to, say, 208 compute 8 rows of garbage every step?
5. MISCONCEPTION: That a full graph freezes each request's length, so all requests must be padded to one length (lesson 3's static batch). The page says lengths are read from GPU tensors the graph does not fix, but only in one clause.
6. FOLLOW: 4

## 7 The mixed-step price

1. LOST AT (main line): "FlashAttention 2 works in tiles (a tile: the block of query rows one group of GPU threads computes together, 64 rows in the kernel a paged cache uses here, every row using each block of keys and values the group loads; flash_fwd_launch_template.h L181)." Nothing earlier tells me how FlashAttention computes attention: that it loads a block of keys and values into fast on-chip memory once and reuses it for every query row in the tile. Without that picture I cannot see why putting 7 heads' single queries in one tile saves reads, or why a prompt "fills a tile on its own". hw0 gives me SMs, L2 and DRAM, but not this reuse. I had to reconstruct the mechanism, and I am not sure I did it right: is a decode-only tile mostly empty rows when unpacked?
2. UNEXPLAINED: "about -4.5 + 17.6 ms per 100,000 cached tokens" (the form "-4.5 + 17.6 ms per" is hard to parse as a line); "cached tokens in the step" (whose caches, only the decoding requests'?); "group of GPU threads"; "max_seqlen_q == 1"; "its longest query setting the shape"; "about 4.5 by the slopes (approximate, inferred; aside)" (in the main line, the slopes being compared are not named); "wide capture" in "the price moves under 1 ms with eager or wide capture"; three slightly different values of the price (24.3 on the line at 164,000, 24.6 in the step model, 25.1 in the aside at 169,000) with no main-line note that they are the same thing from two fits.
3. EXPLAIN BACK: A step that holds any prompt tokens beside a full batch of decodes costs about 25 ms more than its decodes (0.099 ms each) plus its prompt (30.0 ms per 512 tokens), and the extra grows with the decoding requests' cached tokens. The cause: the 7B's 7 query heads share each key-value head. When every request has one query token, FlashAttention 2 packs those 7 queries into one tile and reads each request's cache once. A prompt in the same attention call turns packing off for every request, so the cache is read several more times, about 4.5. Graphs do not help, because the slow part is attention, which piecewise graphs leave out; Triton attention nearly removes the price. The price is paid once per step, so a request's share is the price divided by the prompts' worth in its step. That predicts 16.0 requests a second for the closed loop (3.42 per step), 14.5 for random arrivals (1.79) and 12.5 evenly spaced (1), close to what was measured.
4. QUESTIONS:
   - "one prompt turns the packing off for every request in the step": with lesson 5's chunked prefill, a 12,040-token document read in 6 pieces lands in 6 mixed steps. Does it pay the price 6 times? Is part of lesson 5's 127 to 166 ms stutters this price?
   - "Requests that arrive together pay it together": should the scheduler hold prompts back to group them? (Answered only inside the closed fits aside, which is the wrong place for a design question.)
   - "Triton nearly removes the price, and the closed loop's ceiling rises from 16.3 to 17.7": why does vLLM pick FlashAttention 2 here at all? And does the price exist on a datacenter GPU with FlashAttention 3, which the aside says packs differently?
5. MISCONCEPTION: That the prompt's own tokens are what is slow in a mixed step, or that the price is paid per prompt like the prompt's cost. The page says the decodes' attention slows and the price is per step, but the closing table's "share of the price" is easy to misread as a per-prompt fee.
6. FOLLOW: 2

## 8 Async scheduling

1. LOST AT: None.
2. UNEXPLAINED: "keeps at most two steps in flight" (fine); "CUDA events" (defined in the aside); nothing else.
3. EXPLAIN BACK: Without async, the GPU idles while the CPU waits for a step's tokens, updates requests and schedules the next step. With async, the CPU schedules step N+1 while the GPU runs step N, counting each running request as one token longer (a placeholder); the model runner takes the real token from step N's output on the GPU. The cost: a request that hits its end or stop token in step N still gets one wasted token computed in step N+1, though not one that hits max_tokens, which is known in advance. On the desk, turning it off cost 4% at 1 user, 7% of output at 64 users and 5% at 256.
4. QUESTIONS:
   - "at 64 users output fell from 3,203 to 2,981 tokens a second (7% fewer), and at 256 users from 4,173 to 3,980 (5% fewer)": why is the loss largest at 64? Does the CPU's per-step work grow with the number of requests faster than the step does?
   - "A request whose step-1 token is its end token (or a stop token)": what about stop strings, which the API server checks after detokenizing? How many tokens past the stop string does the engine compute before it is told to drop the request?
   - Does scheduling one step ahead delay each streamed token by a step?
5. MISCONCEPTION: That async adds one step of latency to every token, since tokens are "processed" a step late.
6. FOLLOW: 5

## 9 The knobs that matter

1. LOST AT: None in the main line.
2. UNEXPLAINED: "0.9 (pinned; unset means 1.0 in 0.35)" (why does the course pin 0.9 if the default is 1.0, and does 1.0 leave room for anything else on the card?); "/metrics" and "vllm:" names used before section 10 defines them (flagged as forward); "activations" (fine for me); "DGX Spark", "GB10" (glossed); "FlashInfer" (glossed as another library).
3. EXPLAIN BACK: About a dozen start-up flags decide this course's numbers: the cap, the budget, the memory share, the context length, prefix caching, chunked prefill, block size, graphs, async, the attention backend, the cache's number type and tensor parallel. Their defaults depend on the card: under 70 GiB gets 256 and 2,048, an H100 or H200 1,024 and 8,192. So check the values on the running server, from its start-up log, step log or metrics. vLLM's default backend was not the fastest on the desk: Triton gave about 12% more output at 256 users, and the mixed-step price accounts for most of that.
4. QUESTIONS:
   - "vLLM picks the request cap and the token budget by GPU memory": why memory and not compute? A big-memory card can hold more caches, but the budget sets step time, which is compute.
   - "Triton 4,597, about 12% more": does switching backends change the answers (lesson 2's batch invariance), or only the speed?
   - "vLLM's choice is made for the many cards it supports": is FlashAttention 2 chosen because FlashAttention 3 and 4 do not run here? Is it still the default on an H100?
5. MISCONCEPTION: That this course's values (256, 2,048, FlashAttention 2) are vLLM's defaults everywhere, so results transfer to an H100 unchanged.
6. FOLLOW: 4

## 10 Metrics that diagnose

1. LOST AT (main line, mild): "To turn the first log-probability into text, vLLM reads the tokenizer's word-start marker once by dumping the whole tokenizer to JSON (79 ms, then cached; aside)." Why a log-probability needs a word-start marker is only in the aside (SentencePiece's "▁"). The main line asks me to accept it.
2. UNEXPLAINED: "word-start marker"; "event loop" (glossed in a clause, fine); "Prometheus" (glossed); the histogram names are listed, but not where each one's clock starts and stops (queue time from where to where?).
3. EXPLAIN BACK: vLLM publishes gauges (current values such as running, waiting and cache use) and histograms (per-request times in buckets) at /metrics. The step log records each step's prompt and decode work, its GPU time and its cache use, and did not slow the desk. A slow server is read from the outside in: slow first tokens with fast steps point to queueing, mid-stream stalls to preemption, bursty tokens to mixed or long-prompt steps, and a client delay the metrics miss to work outside the engine core. The 85 ms first-reply delay was the API server dumping the tokenizer to JSON once to find its word-start marker, after vLLM's TTFT had already stamped the first token.
4. QUESTIONS:
   - "those 79 ms likely delay every other stream once as well": in production, is this a one-off per server start, or per new tokenizer or model? Should warm-up always include a log-probability request?
   - "a gauge is a value now": if Prometheus scrapes every few seconds, does a gauge miss a short stall, such as a 917 ms freeze?
   - "Its GPU time includes any gaps while the CPU was still launching work": so is the step log's "GPU time" really GPU time? Can I trust it to compare backends?
5. MISCONCEPTION: That num_requests_waiting at 0 means nobody waits, so the server is fine (addressed only in the closed check).
6. FOLLOW: 4

## 11 Kernels on new hardware

1. LOST AT: None in the main line; the three layers are laid out clearly.
2. UNEXPLAINED: "DeepGEMM"; "Give each engine its own CUDA_HOME" (each vLLM server? each attention backend? "engine" has meant the whole vLLM server so far); "a second copy of CUDA whose handles ... the first does not know" (the first copy is presumably the pip CUDA that PyTorch loads, but this is not stated); "AT SCALE" appears as a heading with nothing under it.
3. EXPLAIN BACK: GPU kernels are shipped as machine code for specific compute capabilities, which does not run on a newer major generation, and optionally as PTX, which the driver compiles at load time only if the driver is at least as new as the compiler that wrote the PTX. vLLM 0.35.0's wheel shipped sm_80 code plus CUDA 13.2 PTX, and the desk's CUDA 13.1 driver refused the PTX. The fix was to rebuild three kernel libraries for sm_120 with CUDA 13.0's compiler, after relaxing a GCC version check. FlashInfer failed separately because its run-time compiled kernels linked an old system CUDA runtime. The method: find which layer refused, compare what the library contains with what the machine has, then get a wheel for the card, rebuild, or use a backend that compiles on the machine, such as Triton.
4. QUESTIONS:
   - "sm_100 the B200's, sm_120 the RTX 5090's": section 6 called the B200 "the same NVIDIA generation as the RTX 5090". Which is it, and does B200 machine code run on the 5090?
   - "Shipped as sm_80 machine code plus PTX": why does a wheel released 2026-12-08 ship no sm_120 machine code for a card already on sale?
   - "vLLM's Triton attention worked from the start: Triton generates machine code on the machine": is that also why Triton was faster even at 1 user in section 9, because FlashAttention 2 is an sm_80-era design?
5. MISCONCEPTION: That the "CUDA 13.1" nvidia-smi prints is the CUDA installed for programs, so a package built with 13.2 just needs "CUDA upgraded", when it is the driver that has to be newer.
6. FOLLOW: 4

## Summary for later

Clear and complete against the sections. One mismatch: the summary gives the price as "about 25 ms here", while sections 7 and 9 and the puzzle table use 24.6. That is fine once the reader knows the two fits; a newcomer who skipped the aside sees two numbers.

## The three places most likely to make a newcomer give up

1. Section 7's "Why: head packing" paragraph. It is the lesson's central mechanism, and it rests on how FlashAttention 2 tiles and reuses key and value blocks, which no earlier lesson taught. It is written at code level (tiles of 64 rows, max_seqlen_q == 1, line numbers) with the plain picture missing. Around it sit five values of the price (24.3, 24.6, 25.1, the fitted line, about 25) and two fits.
2. The opening puzzle's numbers. 16.3 (whole run, median of 3) against 15.2 (one repeat, batch-full window, answer tokens ÷ 256), next to lesson 5's "about 14" and a later 13.9. The reader cannot tell how big the real gap is until a closed aside deep in section 7.
3. Section 3's waves paragraph and table, which argue from "the price" before it is defined, with counts (17% against 51%, 4.4 against 1.8, 3.42 against 1.79) whose relation needs the aside. A reader who checks 0.17 × 3.42 against one finish per step will also wonder whether the closed loop's window is a steady state.

## The single change that would help most

In section 7, before the code details, give head packing a two- or three-sentence plain picture: FlashAttention loads a block of a request's keys and values into fast on-chip memory once and uses it for every query row in its tile; a decoding request has one query row per head, so with GQA the 7 heads that share a key-value head can fill one tile and read the cache once; a prompt in the same call forces one head per tile for every request, so each decoding request's cache is read once per head. If possible, show it in the existing figure with the tile's rows drawn. Move the file and line references and the tile size to the aside. Next most useful: state the puzzle in the opening with one comparable measure and one sentence on why it differs from lesson 5's 14.

## Smaller inconsistencies noticed on the way

- Section 6 says the B200 is "the same NVIDIA generation as the RTX 5090"; section 11 gives them different major compute capabilities (sm_100 against sm_120), and machine code does not cross majors.
- Section 3: the 1-user prompt step is "32.8 ms", "what lesson 1 measured"; lessons 0 and 1 said 33.1 ms.
- Section 4: a block name is "a hash of the block's tokens", where lesson 4 taught a hash chain that includes the previous name.
- Section 11: an "AT SCALE" heading with no content.
- Section 5: "row" and "slot mapping" reuse lesson 3's "slot" (a request's row) for a token's cache position.
