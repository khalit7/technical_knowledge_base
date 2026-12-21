# Cold read, lesson 6 (text_v2), as the newcomer described in the prompt

## Opening: Where we are / This lesson's question / Setup

1. LOST AT (main line): "While it was full, the desk read 13.9 prompts a second and finished 15.2 answers a second, about 14.6 requests' worth (their mean)." If the batch stays full, every finish frees exactly one place for one admission, so why do prompts read and answers finished differ by 1.3 a second, and why is their mean the right figure to set beside the closed loop's whole-run 16.3? The comparison is also whole run against a batch-full window, which the main line does not explain (the aside in section 6 does, much later).
2. UNEXPLAINED: "with its GPU code rebuilt for this card" (forward to section 10, fine); "vLLM's Transformers backend (... model_executor/models/registry.py L820 ...)" (what a "modeling backend" is; a newcomer cannot judge "this lesson's mechanisms are unchanged by it"); "numbers.json"; "FlashAttention 2" (only "the attention code vLLM picks"); "end of answer ignored" (fine from lesson 5's checklist); "medians of 3 repeats on one server start per configuration"; "the batch fills" at 18 a second (why 18 is above the desk's limit: lesson 5 gave about 14, so fine if the reader connects it).
3. EXPLAIN BACK: The course runs the 7B in bf16 under vLLM 0.35.0 on one RTX 5090, and earlier lessons treated vLLM as a box with settings. Two measurements do not fit that box: the same requests give 16.3 answered a second from a closed loop of 256 users but only about 14.6 a second from random arrivals that keep the batch full, and the first log-probability request after a start arrives about 85 ms late without vLLM's own TTFT seeing it. The lesson opens the engine to find where both come from, and will teach ten named ideas, from the process split to kernels on new hardware.
4. QUESTIONS:
   - "about 14.6 requests' worth (their mean)": why do prompts read and answers finished differ if the batch is full, and why average them?
   - "Same work per request, same GPU, always busy: what does the engine do differently?": is the closed loop's 16.3 measured over the same kind of window as the random run's number, or is part of the gap just the window?
   - "vLLM's own time-to-first-token metric did not see the delay": where exactly do vLLM's TTFT clocks start and stop? (Answered only in section 9.)
5. MISCONCEPTION: That random arrivals are slower because they leave the GPU idle part of the time (the text says "always busy", but a newcomer carries lesson 5's queueing picture and will reach for idleness first).
6. FOLLOW: 3

## 1 The process split

1. LOST AT: None in the main line. In the AT SCALE box, "one engine core per data-parallel copy of the model" uses "data-parallel" with only "copy" as its gloss (enough to compute the count, not to know what it means).
2. UNEXPLAINED: "shared memory" (the resource_tracker row); "55" and "68" threads (why so many in a process whose point is one Python loop?); "H200"; "702,464 tokens against 236,544" (the reader must work out why tensor parallel nearly triples, not doubles, the room: half the weights freed per card plus half the bytes per token); "--api-server-count" ("at high request rates": how high?).
3. EXPLAIN BACK: vLLM runs as separate operating-system processes that talk by messages: an API server that does HTTP, the chat template, tokens to text, stop strings and streaming, and an engine core that runs the scheduling loop and, with one GPU, the model. The split exists because Python runs one thread of Python at a time (the GIL), so front-end work in the loop's process would make the GPU wait. With tensor parallel the engine core holds no GPU memory and one worker per GPU holds that card's share. Messages go over ZeroMQ, packed with msgpack, and the engine core has its own input and output threads so the loop never waits on a socket. Because the engine core sees only token ids, stop strings are checked in the API server, which then tells the engine core to drop the request.
4. QUESTIONS:
   - "At high request rates the one API server process can become the bottleneck before the GPU does": at what rate on the desk, and how would I see it happening?
   - "each holding 28,864 MiB on its own card ... the freed memory becomes cache room (702,464 tokens against 236,544 on one card)": why almost three times, not two?
   - "Inside the engine core, one thread receives messages and one sends them": if Python runs one thread at a time, do these threads not compete with the loop for the GIL?
5. MISCONCEPTION: That the split removes the CPU from the GPU's way entirely, so the engine core's own per-step CPU work is free (section 7 later shows it is not).
6. FOLLOW: 5

## 2 The engine loop

1. LOST AT: None. The log line is decoded in full.
2. UNEXPLAINED: "iteration elapsed time: 151.89 ms" is called "GPU time" here, but only section 9 says it is measured between CUDA events and includes CPU gaps; "step 70 of the first repeat" (why that step is a wave-fill step only becomes clear in section 3); the Check yourself answer depends on section 7 (in an aside, acceptable).
3. EXPLAIN BACK: The engine core runs an endless "busy loop": each turn it takes new requests from its input queue, calls schedule() to choose which requests run and how many tokens each, has the KV cache manager find blocks, runs the model once on all the chosen tokens, samples a token for every request whose prompt is complete, updates the requests (end token, stop ids, max_tokens, freeing blocks of finished ones) and sends the new tokens to the API server. A real step at 256 users held 5 prompts (1,800 prompt tokens, some of them pieces) and 248 next tokens, exactly the 2,048-token budget, and took 151.9 ms. There is no separate prefill or decode phase: every step is the same calls with whatever mix the scheduler chose. An engine is a scheduler wrapped around a model runner.
4. QUESTIONS:
   - "There is no prefill phase and no decode phase": lesson 1 taught prefill as compute-bound and decode as memory-bound; is that distinction gone, or does it just live inside one step now?
   - "the other 3 still waiting (they were all running by the next step)": if the budget was used up in this step, what freed room for 3 more prompts in the very next one?
   - "Sample. For every request whose prompt is now complete": so a request whose prompt piece did not finish produces no token in that step, and its user sees nothing yet?
5. MISCONCEPTION: That "iteration elapsed time" is pure GPU work (the page calls it GPU time here and corrects it only in sections 7 and 9).
6. FOLLOW: 5

## 3 The scheduler

1. LOST AT (main line): "if there are not enough free blocks for it, admissions stop for this step and everyone behind it waits too (L1540)." Why not skip to a smaller waiting request that would fit? The rule is given without its reason.
2. UNEXPLAINED: "num_tokens_with_spec" / "draft tokens with speculative decoding, lesson 10" (flagged as later; fine); "32.8 ms" for the 512-token prompt step against lesson 1's 33.1 ms prefill (small, but a careful reader notices two values); the table's two rows multiplied give 0.17 × 4.4 = 0.75 prompts per step for the closed loop and 0.51 × 1.8 = 0.92 for random arrivals, so random arrivals read more prompts per step yet fewer per second: the reader needs "its steps are longer" said here, not only in section 6.
3. EXPLAIN BACK: Each request is two numbers, tokens already computed and tokens it has, and the scheduler closes the gap within three limits: the 2,048-token budget, the 256-request cap and the free blocks. It serves running requests first in admission order (preempting the last admitted if a running one needs a block and none is free), then admits waiting requests in arrival order, but only if nobody was preempted this step, cutting prompts to the remaining budget. Under load admissions follow finishes. The closed loop's 256 users start together, are admitted about four prompts a step, and, with every answer exactly 256 tokens, finish and return in fours, so prompt-carrying steps are fewer (17%) and fuller (4.4 prompts); random arrivals stay staggered (51% of steps, 1.8 prompts).
4. QUESTIONS:
   - "admissions stop for this step and everyone behind it waits too": why strict arrival order rather than admitting whatever fits?
   - "With real traffic, whose answers vary in length, a closed loop's waves would blur after a few rounds; here each user sends only 2 requests": so is the closed loop's 16.3 partly an artefact of equal-length answers and only two rounds, and would a long real closed loop end up near the random-arrival number?
   - "Prompts (or pieces) in such a step, on average": does a prompt that is chunked across two steps count twice here?
5. MISCONCEPTION: That the closed loop wins because it sends requests faster or more evenly, rather than because its admissions arrive in clumps.
6. FOLLOW: 4

## 4 The KV cache manager

1. LOST AT: None.
2. UNEXPLAINED: "takes them out of the free queue" on a prefix hit (what if the matching blocks are held by another running request, so not in the free queue at all?); "named ones still findable until handed out again" is clear; the long allocate_slots cell is understandable but heavy.
3. EXPLAIN BACK: The KV cache manager, part of the scheduler, owns the blocks lesson 4 built, and only the scheduler calls it. When admitting a request, get_computed_blocks looks up its full prompt blocks by name; for every request given tokens, allocate_slots takes blocks from the front of the free queue (or says no, so the scheduler preempts or stops admitting) and names blocks this step will fill with known tokens before the step runs; when a request finishes or is preempted, free returns its blocks to the back of the free queue, names kept. On the desk the closed loop used a median 64% of the 3,696 blocks and could need at most 3,072, so no preemption happened.
4. QUESTIONS:
   - "a hit puts the found blocks in the request's table and takes them out of the free queue": what happens when the matching block belongs to a request that is still running?
   - "names every block that this step will fill ... before the step runs": what if the step fails or the request is preempted before the step writes the block; is a named but unwritten block ever found by another request?
5. MISCONCEPTION: That the step log's "GPU KV cache usage" includes freed but still named (cached) blocks.
6. FOLLOW: 5

## 5 The model runner (Model Runner V2)

1. LOST AT: None in the main line; "Build the attention backend's metadata" uses "attention backend" before section 8 names the knob (guessable).
2. UNEXPLAINED: "attention backend"; "staged block-table writes" ("staged" not explained); "copy them back to the CPU without waiting for the copy" (a PyTorch user may know non-blocking copies, but the page leaves it to section 7); "slot" (lessons 0 and 3 used "slot" for a request's row of the batch; here it is a row of the GPU tables, compatible but not said to be the same); "Triton" (glossed).
3. EXPLAIN BACK: The model runner turns the scheduler's decision into GPU tensors, runs the forward pass and hands scores to the sampler. Model Runner V2, the only runner for NVIDIA GPUs since v0.34.0, gives each request a fixed slot whose tokens, computed count and block table live in GPU tables, so each step the CPU sends only changes. Small Triton kernels build each step's token ids, positions and slot mapping (block id × 64 + offset) on the GPU, and the last step's sampled tokens are read where they already are. The reason: a full 256-request decode step is about 25.1 ms of GPU time, and a CPU rebuilding all inputs from Python lists each step would make the GPU idle.
4. QUESTIONS:
   - "Each request gets a fixed slot (a row number) when it arrives and keeps it until it ends": when it arrives at the server, or when it is admitted? How many slots are there (256)?
   - "if the CPU needed even a few milliseconds per step to rebuild every input from Python lists": how long did the old V1 runner actually take per step, so I can see what was won?
5. MISCONCEPTION: That the model runner keeps its own queue of requests and decides which run (the Tempting box addresses the copy, not who decides).
6. FOLLOW: 4

## 6 CUDA graphs (and the puzzle)

1. LOST AT (main line): "Attention is left out for a step that carries a prompt because FlashAttention 2's recorded graph uses its one-token-per-query path (below), which is wrong for a step with a longer query in it." The reader does not yet know what the one-token-per-query path is, and more basically why attention, unlike the matmuls, cannot be recorded for any mix (its work depends on each request's lengths, not only on the step's token count, which is never said). The second, harder stop is "take each step's time beyond a decode-only step with the same requests and cache, less its prompt tokens' cost": how a "decode-only step with the same requests and cache" is known for a mixed step is in the aside only (a second fit).
2. UNEXPLAINED: "35 sizes captured, 1 to 256" and "51 sizes" (which sizes, and how much padding a step pays); "FULL_AND_PIECEWISE", "max_prefill_cudagraph_capture_tokens" (named, fine); "B200 (data-centre Blackwell)"; "the fit is off by 0.5 ms on the median step"; negative extras "-0.8", "-2.4"; "17.6 ms per 100,000 cached tokens" with "24.6 ms ... a median of about 169,000 cached tokens": 17.6 × 1.69 = 29.7, not 24.6, so the line must have a negative intercept, which is not stated (the summary's formula repeats it as if proportional); "about 4.5 more reads" (17.6 ÷ 3.9, stated as an inference without the division); "tile" and "group of GPU threads" (the hardware lesson taught lanes and SMs, not threads or tiles; glossed in a clause); "mha_varlen_fwd"; "Triton attention" as a backend (appears here before section 8 introduces backends as a knob).
3. EXPLAIN BACK: A CUDA graph records a step's GPU launches for fixed shapes and replays them with one call; vLLM records full graphs for next-token-only steps up to 256 requests, piecewise graphs (attention run eagerly) for other steps up to 512 tokens, and runs larger steps eager. On the desk graphs are worth about 1.0 ms per token at 1 user and 1.6 ms per full step at 256, a small share of 10 to 25 ms steps. A fitted step model near a full batch gives 0.099 ms per decoding request, 30.0 ms per 512 prompt tokens and 24.6 ms once if any prompt is present; a request then costs one decode step's worth plus its prompt plus the 24.6 ms divided by how many prompts shared its step, which gives 16.4 a second for the closed loop's 4.4 prompts per step and 14.5 for random arrivals' 1.8, matching the measurements. The price is not the missing graph (graphs for every mixed step or none change nothing) but FlashAttention 2: one longer query in its single per-layer call turns off the packing of the 7 query heads that share a key-value head, so each head reads the cache on its own; it grows with the cached context and nearly vanishes with Triton attention (closed loop 17.7 a second).
4. QUESTIONS:
   - "A piecewise graph records the parts between the attention layers and runs attention itself eagerly between them": why is attention the one part that cannot be recorded for any mix of prompts and next tokens?
   - "vLLM makes one such call per layer for the whole step, so one prompt in the step ... turns the packing off for every request in it": why does vLLM not make two calls, one for the decodes (packed) and one for the prompt? And why does packing need every query to be exactly one token?
   - "Graphs saved about 1.0 ms per token at 1 user (9%)": the hardware lesson measured 4.66 µs of CPU per eager kernel and a 0.5B step that was mostly launch time; the 7B has even more kernels, so why does eager cost only 1 ms here?
   - "Evenly spaced (one prompt a step) ... 12.5": is this the same thing as lesson 5's evenly spaced ceiling of about 12.7? The page never links them, and it is the strongest confirmation of the model.
5. MISCONCEPTION: That the mixed-step price is a fixed 24.6 ms charge for mixing, rather than extra cache reads that grow with the cached context (the page says it grows, but the step model, the request-cost table and the knob table all quote 24.6 as if constant). A second likely one: that the price is a property of the prompt, when it is paid by the decoding requests' cache reads.
6. FOLLOW: 2 (the CUDA-graph part alone would be 4; the puzzle sub-part, with two fits, a grouped table, negative values and a kernel-source mechanism, is where a newcomer loses the thread)

## 7 Async scheduling

1. LOST AT: None.
2. UNEXPLAINED: "keeps at most two steps in flight" (fine); "unless a feature in use does not support it" (which features?); how step 2's kernels know step 1's token is ready on the GPU (GPU work runs in order on one stream, not said).
3. EXPLAIN BACK: Without async scheduling the loop is strictly serial, so every millisecond of CPU scheduling, updating and input preparation is a millisecond the GPU idles. With it, the engine schedules step N+1 while the GPU runs step N, counting each running request as having one more (placeholder) token, and the model runner takes that token from step N's output on the GPU. The price is one thrown-away token for a request that ends on an end or stop token, not for one that reaches max_tokens, which the scheduler can predict. On the desk turning it off cost 4% at 1 user, 7% of output at 64 users and 5% at 256.
4. QUESTIONS:
   - "the model runner takes the token it needs for step 2 straight from step 1's output on the GPU": what guarantees step 1 has finished writing it before step 2 reads it?
   - "on a faster GPU, or a smaller model, whose steps are shorter, the same CPU work is a larger share": and if the CPU's work per step becomes longer than the GPU's step, does async still hide it, or does the GPU wait anyway?
   - "at 64 users output fell ... (7% fewer), and at 256 users ... (5% fewer)": why is the loss largest at 64?
5. MISCONCEPTION: That async scheduling hides all CPU overhead whatever its size; it can hide at most one GPU step's worth.
6. FOLLOW: 5

## 8 The knobs that matter

1. LOST AT (main line): the table's check column, "vllm:num_requests_running never passes it (256 at 256 users)": /metrics and these metric names are introduced only in section 9.
2. UNEXPLAINED: "the A100 and the GB10 are kept on the small defaults" (what GB10 is, and why an 80 GB A100 is an exception); "unset means 1.0 in 0.35" (surprising, no reason); "-cc '{"cudagraph_mode": ...}'" (what -cc is); "/metrics", "vllm:num_requests_running", "vllm:prefix_cache_hits", "vllm:prefix_cache_queries"; "FlashInfer" (a third backend, never described); "the world's backend comparison and ... the world's sweep" (the 4,118 / 4,128 / 4,173 reconciliation is hard to parse for a newcomer).
3. EXPLAIN BACK: About a dozen start-up flags decide this course's numbers, and their defaults depend on the card: under 70 GiB vLLM picks a 256-request cap and 2,048-token budget, from 70 GiB 1,024 and 8,192, from 160 GiB 1,024 and 16,384. Each knob trades something (more requests against slower steps, a bigger budget against longer mixed steps, block size against block-table length) and each can be checked on the running server from the start-up log, the step log or the metrics. The default attention backend was not the fastest on the desk: Triton gave about 12% more output at 256 users, mostly because it barely pays the mixed-step price. Copying a guide's flags gives a different engine on a different card; check each value.
4. QUESTIONS:
   - "at 256 users FlashAttention 2 ... 4,118 output tokens a second; FlashInfer 4,571": does FlashInfer avoid the mixed-step price too, and if so why?
   - "At 1 user: 9.73, 9.53 and 9.32 ms per token": at 1 user there is no mixed step, so where does Triton's lead come from there?
   - "vLLM's choice is made for the many cards it supports": so why does vLLM pick FlashAttention 2 on this card if it is slower here?
5. MISCONCEPTION: That switching to Triton attention is always better (the page measured one card, one workload).
6. FOLLOW: 3

## 9 Metrics that diagnose

1. LOST AT (main line): the long sentence beginning "The cause is one line of the API server: each log-probability is returned with its token's text, ..." It holds SentencePiece, the "▁" marker, a question asked of a tokenizer that has no marker, and a JSON serialisation, in one sentence; "the tokenizer serialises itself whole to JSON to read it" is stated without why.
2. UNEXPLAINED: "Prometheus" (glossed); "buckets"; "SentencePiece"; "serialises itself whole to JSON"; the gap between the 79 ms timed alone and the 83 to 89 ms extra; "vllm:request_queue_time_seconds", "vllm:kv_cache_usage_perc" (names readable).
3. EXPLAIN BACK: vLLM publishes gauges (values now: running, waiting, cache use) and histograms (per-request times in buckets) at /metrics, plus the step log, whose GPU time is taken between two CUDA events and so includes CPU launch gaps; on the desk logging did not slow the server. A slow server is read from the outside in, with a symptom table pointing to queueing, preemption, the step itself, long mixed steps, or time outside the engine core. The late first reply is the API server's: to return a log-probability's text it asks the tokenizer for its leading-space marker, and the first time that call serialises the whole tokenizer (79 ms alone), after vLLM's TTFT has already stamped the first token. vLLM's TTFT runs from the API server receiving the request to the API server receiving the first token, so network, client and API-server work after that are outside it.
4. QUESTIONS:
   - "the first time it asks, the tokenizer serialises itself whole to JSON to read it": why would asking for a marker need the whole tokenizer as JSON?
   - "timed alone on the CPU, that call took 79 ms the first time": the API server is one Python process; while it spends 79 ms on this, are every other user's streams frozen too?
   - "warm-up requests absorb it" (aside): is this a problem a production server would hit after every restart, and is it reported as a vLLM issue?
5. MISCONCEPTION: That vLLM's TTFT histogram is the user's TTFT minus only the network.
6. FOLLOW: 4

## 10 Kernels on new hardware

1. LOST AT (main line): the FlashInfer row, "FlashInfer compiles its kernels at run time and linked them to the system's old CUDA 11.5 runtime library, a second copy of CUDA whose handles ... the first does not know." The page never separates the driver, the CUDA runtime library and the compiler (toolkit), so "a second copy of CUDA" and "runtime library" cannot be placed.
2. UNEXPLAINED: "mixture-of-experts kernels" (what mixture-of-experts is, and why a dense 7B needs them rebuilt); "GCC", "DeepGEMM"; "runtime library", "linker", "run-time linker"; "CUDA 13.0's compiler" (why 13.0 rather than 13.1); "cuobjdump --list-elf", "strings" (named, usable); "The compiler stack" page (not among the lessons read).
3. EXPLAIN BACK: Kernels ship as machine code for particular GPU generations (compute capabilities such as sm_80 or sm_120), and machine code for one does not run on another; a library may add PTX, which the driver compiles on load only if the driver is at least as new as the compiler that wrote it. vLLM 0.35.0's wheel, built with CUDA 13.2, shipped sm_80 code plus CUDA 13.2 PTX, which the desk's CUDA 13.1 driver refused, so three kernel libraries were rebuilt for sm_120 with CUDA 13.0; the rebuild's GCC check was relaxed; FlashInfer failed because its run-time compiled kernels linked an old CUDA 11.5 runtime. The method: find the refusing layer, compare what the library contains with what the machine has, then use a wheel for the card, rebuild, or a backend that compiles on the machine (Triton worked from the start).
4. QUESTIONS:
   - "vLLM's Triton attention worked from the start: Triton generates machine code on the machine": FlashInfer also compiles at run time and failed; why did Triton not pick up the old CUDA 11.5 runtime too?
   - "Shipped as sm_80 machine code plus PTX": why does the default wheel ship no machine code for current cards like sm_120?
   - "with CUDA 13.0's compiler for sm_120 only": why 13.0 and not 13.1, which the driver supports?
5. MISCONCEPTION: That updating vLLM (a newer wheel) fixes such failures, when a newer wheel built with a newer CUDA can cause exactly the PTX failure if the driver is not updated too.
6. FOLLOW: 3

## Summary for later

1. LOST AT: None, except the formula line "a mixed-step price if the step carries a prompt, about 17.6 per 100,000 cached tokens of the decoding batch (24.6 in this workload ...)": at the stated 169,000 cached tokens this gives about 29.7, not 24.6, so a reader who applies the formula gets a different number from the one quoted beside it.
2. UNEXPLAINED: the intercept of the mixed-step price line; otherwise all terms were defined in the body.
3. EXPLAIN BACK: vLLM is an API server plus an engine core whose loop schedules, runs one forward pass and updates every step; the scheduler fills steps within budget, cap and blocks; the KV cache manager moves blocks only on the scheduler's calls; Model Runner V2 keeps requests in GPU slots; CUDA graphs and async scheduling remove CPU launch and scheduling time; a dozen card-dependent knobs and the metrics let you check and diagnose a server. The arrival puzzle is FlashAttention 2's mixed-step price shared by however many prompts land together; the late first reply is a one-off tokenizer serialisation in the API server, outside vLLM's TTFT.
4. QUESTIONS:
   - "step GPU ms ≈ ... about 17.6 per 100,000 cached tokens ... (24.6 in this workload)": what is the full line, intercept included?
   - "Another engine on the same card makes other choices": does SGLang (lesson 7) pay a mixed-step price?
5. MISCONCEPTION: That "random arrivals are slower" is a general law of serving, rather than this engine's attention kernel at this cache fill with equal-length requests.
6. FOLLOW: 4

## The three places most likely to make a newcomer give up

1. Section 6, the puzzle sub-part, from "The price grows with the cached context" to the mechanism paragraph: two fits, a grouped table with negative values and an undefined way of getting "a decode-only step with the same requests and cache", a slope that does not reproduce the quoted 24.6 ms, and a kernel-source mechanism (tiles, mha_varlen_fwd, reshaping) with no picture and no reason why packing needs one-token queries or why vLLM uses one call per layer.
2. The opening puzzle (1): whole-run 16.3 against a batch-full window, two different rates (13.9 prompts, 15.2 answers) averaged to 14.6 without a reason, after a setup paragraph full of file paths and line numbers (registry.py L820, the Transformers backend) that a newcomer cannot weigh.
3. Section 3's "Why the two differ" paragraph: the core of the puzzle's explanation (admissions follow finishes, waves of four, equal-length answers, only two requests per user) sits as one dense note under a table, and the table's own figures (0.75 against 0.92 prompts per step) seem to point the other way until section 6.

## The single change that would help most

Give the mixed-step price its own heading and visual instead of burying it inside "CUDA graphs": define it first ("a step that mixes a prompt with a full batch costs extra, because one long query turns off FlashAttention 2's head packing, so every decoding request's cache is read up to 7 times instead of once"), show a before/after figure of the packing (7 query heads in one tile reading the cache once, against 7 heads reading it separately), state in one sentence why the packing needs one-token queries and why vLLM makes one call per layer, give the price as one line with its intercept that reproduces 24.6 ms at 169,000 tokens, and move the fitting details (the 200-request cut, the second fit, grouping, negative values) into the closed aside. Then link the result to lesson 5's evenly spaced 12.7 a second, which the model's 12.5 confirms.
