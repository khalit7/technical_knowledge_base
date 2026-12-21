# Cold read, lesson 6 (text_v1): what a production engine does each step

Reader: an ML engineer who knows only the summaries hw0, inf0 to inf5 and the transformer page.

---

## Opening: Where we are, What that could not say, the two measurements, Setup

1. LOST AT: main line, a minor stop: "Setup for every desk number on this page unless a figure says otherwise: vLLM 0.35.0 with its GPU code rebuilt for this card (the world's README, "Kernels")". No summary says what "the world" is (a repository? the course's data folder?). I can guess it is the course's shared measurement setup, but I am guessing. A second, smaller stop is in puzzle (2): "the course's client asks for to count tokens". Why would a client need log-probabilities to count tokens? The usage field could count them. I accept it and go on.
2. UNEXPLAINED: "the world's README, "Kernels""; "GPU code rebuilt for this card" (why it needed rebuilding is held back to section 10, and the page does not say so here); "FlashAttention 2 (the attention code vLLM picks on this card)" (that vLLM chooses among several is new, and "attention code" means a kernel only by inference); "--enable-logging-iteration-details" (forward to section 3, fine); "medians of 3 repeats on one server start per configuration" (what a "configuration" is shows up only in section 6); "Model Runner V2" and "Async scheduling" in the list of core ideas (names only, fine for a list).
3. EXPLAIN BACK: The course so far served the 7B on one RTX 5090 with vLLM, split requests into prefill and decode, sampled, batched them into steps under a request cap of 256 and a token budget of 2,048, kept caches in 64-token blocks, and read long prompts in pieces. Two measurements do not fit the idea of vLLM as a box with settings. First, the same requests give 16.3 answers a second from a closed loop of 256 users but only 13.9 from random arrivals at 18 a second, with the GPU always busy in both. Second, after a fresh start the first request that asks for log-probabilities arrives about 85 ms late, and vLLM's own TTFT metric does not see it. The lesson opens the engine to explain both.
4. QUESTIONS:
   - "256 users in a closed loop get 16.3 requests answered a second, but requests arriving at random ... get only 13.9 a second". Lesson 5's summary already gave these ceilings (16.1 for a closed loop of 256, about 14 for Poisson) and a reason: "a step holding a prompt takes 79 ms against 25 for decodes alone and spread-out prompts sit in more steps". Is this the same puzzle, already half answered? And why 16.3 here against 16.1 there?
   - "the first reply that asks for log-probabilities ... arrived about 85 ms late". Lesson 5 said "the first request after a start paid about 85 ms". Is that the same 85 ms? Why does the page now say the first log-probability request rather than the first request?
   - "(more than the desk can serve, so once the batch fills it stays full)". If requests queue up, does it still matter how they arrived?
5. MISCONCEPTION: That the gap comes from the random run doing more work, or from queueing delay counted as lost throughput. The page does say "Same work per request", but a newcomer will still suspect the client.
6. FOLLOW: 4.

---

## 1. The process split: who does what, in which process?

1. LOST AT: None in the main line. One small hitch: "With more than one GPU, one worker process per GPU runs that GPU's share of the model". What a "share of the model" is becomes clear only two paragraphs later (tensor parallel, half of every weight matrix). In the AT SCALE box: "one engine core per data-parallel copy of the model ... plus one coordinator when there are several copies". What the coordinator does is never said.
2. UNEXPLAINED: "Threads 55 / 68" (why so many, and do they matter?); "shared memory" (resource_tracker); "28,924 MiB" (what fills it: the weights, 14.14 GB, plus the cache room, 12.63 GiB, plus what else?); "each holding 28,864 MiB on its own card" (half the weights each, yet the same memory as one card: see question 2); "H200"; "A + DP + N"; "coordinator"; "--api-server-count" (when to use it, and from what rate).
3. EXPLAIN BACK: vLLM runs as separate operating-system processes that talk only by messages. The API server does the HTTP, the chat template, tokenizing and detokenizing, stop strings and streaming. The engine core runs the scheduling loop and, on one GPU, the model itself; with several GPUs, each GPU has its own worker process. The split exists because Python runs one thread of Python at a time (the GIL), so if one process did the text work for hundreds of users, the GPU would wait. Messages travel over ZeroMQ sockets, packed with msgpack, and threads inside the engine core feed queues so the loop never waits on a socket. Because the engine core sees only token ids, stop strings are checked in the API server, which then tells the engine core to drop the request.
4. QUESTIONS:
   - "With one GPU, the model runs inside the engine core." Why does vLLM add worker processes only from two GPUs up? What does the engine core gain from giving its GPU memory away to workers?
   - "two workers ... each holding 28,864 MiB on its own card". Each card holds half the weights, so why is each card about as full as the single card was? (I suspect --gpu-memory-utilization 0.9 turns the freed half into more cache room, but the page does not say.)
   - "At high request rates the one API server process can become the bottleneck before the GPU does". At what rate on the desk, and is the 85 ms of the puzzle an example of it?
5. MISCONCEPTION: That the API server and the engine core each hold a copy of the model, or that the 55 threads mean Python runs in parallel inside one process.
6. FOLLOW: 5.

---

## 2. The engine loop: what happens in one step?

1. LOST AT: main line, a small stop: "5 context requests, 1800 context tokens, 248 generation requests". That makes 253 requests, not 256 users. Where are the other 3 (between requests, waiting, in the API server)? Also, 1,800 ÷ 5 = 360 tokens a prompt, less than 512, so some of these must be pieces, but this is deferred ("section 3"). I can go on, but I am guessing.
2. UNEXPLAINED: "busy loop" (just a name); "update_from_output()"; "the GPU spent 151.9 ms on it" (section 9 later says this time includes CPU launch gaps, so "GPU spent" is loose); "picks how to launch the step (section 6)"; in the aside, "with the overlap of section 7 (on by default)" (used before it is explained; acceptable in an aside).
3. EXPLAIN BACK: The engine core runs an endless loop. Each turn it takes the requests that have arrived, calls schedule() to decide which requests run and how many tokens each gets, makes sure they have cache blocks, runs the model once on all those tokens, samples a token for every request whose prompt is complete, updates the requests (ending finished ones and freeing their blocks), and sends the new tokens to the API server. A real step at 256 users held 1,800 prompt tokens from 5 requests and 248 next tokens, exactly the 2,048 budget, and took 151.9 ms. The engine has no separate prefill and decode phases: every step is the same calls on whatever mix the scheduler chose. "An engine is a scheduler wrapped around a model runner."
4. QUESTIONS:
   - "at 256 users a request often waits several steps (lesson 5's queueing)". In a closed loop of 256 users with a cap of 256, a new request arrives only when its user's last one finished, so a place is free. What makes it wait: the budget (about 1,800 tokens left means at most three or four 512-token prompts a step)? The page does not say.
   - "There is no prefill phase and no decode phase". Lesson 1 split a request into prefill and decode. Is that split now wrong, or is it a property of a request's tokens rather than of the engine?
   - "A request that arrives while a step runs waits for the next turn." With 150 ms steps, is that wait a noticeable part of TTFT?
5. MISCONCEPTION: That "no prefill phase" means prefill no longer exists or no longer costs compute. It still does: it is simply mixed into steps with decodes.
6. FOLLOW: 4.

---

## 3. The scheduler: who runs this step, and how many tokens each?

1. LOST AT: main line: "Then, only if nobody was preempted in this step and fewer than 256 are running, waiting requests in arrival order: each is looked up in the prefix cache, its prompt cut to what is left of the budget (lesson 5's chunked prefill), and given blocks; the first that does not fit stops the admissions." Since a prompt is cut to the budget, "does not fit" must mean blocks (or the cap), but the sentence does not say which. And does a big request at the head block small ones behind it? Second, in the paragraph under the table: "random arrivals come one at a time, so prompts land one or two per step". The opening said 18 a second is "more than the desk can serve, so once the batch fills it stays full". So there is a queue, and a newcomer is admitted only when a running request finishes. Arrival timing should then no longer matter; what should matter is when requests finish. I could not reconcile this from the page (see section 6).
2. UNEXPLAINED: "num_tokens_with_spec"; "draft tokens with speculative decoding, lesson 10" (flagged as later, fine); "A decoding request with 700 tokens and 699 computed needs 1" (why 699 and not 700, namely that the newest sampled token's keys and values are not yet in the cache, is left for the reader to work out); "32.8 ms" for the 512-token prompt against lesson 0 and 1's 33.1 ms (a small difference, unremarked); "449 steps ... 232"; "in bunches" (why requests finish in bunches is not stated).
3. EXPLAIN BACK: Before every step, schedule() hands out tokens until the budget (2,048), the cap (256 running) or the free blocks run out. Each request is just two numbers, tokens computed and tokens it has, and the scheduler closes the gap: 512 for a new prompt, 1 for a decoding request, fewer for a prompt found in the prefix cache. Running requests go first in admission order, and a running request that needs a block when none is free causes the most recently admitted request to be preempted. Waiting requests come next in arrival order, but only if nobody was preempted, with their prompts cut to the remaining budget. The step log shows the closed loop carries prompts in 17% of its steps, 4.4 at a time, and random arrivals in 51%, 1.8 at a time.
4. QUESTIONS:
   - "In the closed loop, requests finish in bunches, so their replacements arrive together". Why do they finish in bunches? Is it because the first wave was admitted about four at a time (2,048 ÷ 512 = 4, and 4.4 is close to that) and every answer is exactly 256 tokens? With real, varied answer lengths, would the bunches survive, and would the closed loop's advantage vanish?
   - "random arrivals come one at a time, so prompts land one or two per step". At 18 a second the queue is never empty, so why doesn't the scheduler admit several waiting prompts in one step?
   - "the first that does not fit stops the admissions". Is this head-of-line blocking on purpose (fairness), and what does it cost?
5. MISCONCEPTION: That random arrivals are worse because the GPU sometimes sits idle waiting for them. The page's own numbers say the GPU is always busy, and a newcomer can easily slide back to the idle-GPU story.
6. FOLLOW: 3.

---

## 4. The KV cache manager: where do blocks come and go in the loop?

1. LOST AT: None in the main line. A pause at the table row for allocate_slots: "names every block that this step will fill with tokens already known, before the step runs". Naming a block before its keys and values exist is surprising, and no reason is given.
2. UNEXPLAINED: "block names (a hash of the block's tokens ...)" (lesson 4 said a hash chain that includes the previous name; this simpler wording may make a reader think it is a different scheme); "tokens already known" (I take it to mean prompt tokens, as opposed to answer tokens not yet sampled, but that is a guess); "KVCacheManager" as "the part of the scheduler" (an object owned by the scheduler?).
3. EXPLAIN BACK: The KV cache manager owns the blocks lesson 4 built: the block pool, the free queue, block tables and block names. The scheduler alone calls it, at three moments. On admission, get_computed_blocks looks the prompt's full blocks up by name and reuses any hits. For every request given tokens, allocate_slots takes blocks from the front of the free queue and names the blocks this step fills with known tokens. When a request finishes or is preempted, free puts its blocks at the back of the queue, still findable by name until reused. The model runner only writes where the block table points. On the desk the 256-user loop needed at most 3,072 of 3,696 blocks, so nothing was preempted.
4. QUESTIONS:
   - "names every block that this step will fill with tokens already known, before the step runs". Why name before the step runs? Could another request in the same step "hit" a block whose keys and values are not written yet?
   - "Takes new blocks from the front of the free queue". Lesson 4 said unnamed blocks are reused before named ones. Is that still so, or does the front of the queue now mean simply the oldest?
   - "All cache memory is set aside once at start-up". What happens when the cache is never more than 64% full: is the other 36% simply idle, and would a lower --gpu-memory-utilization be just as good here?
5. MISCONCEPTION: That free() erases a finished request's cache. Its named blocks stay findable until they are handed out again (the aside says this, but the main line puts it only in a table cell).
6. FOLLOW: 4.

---

## 5. The model runner: from a schedule to a forward pass

1. LOST AT: None in the main line. "Prepare attention. Build the attention backend's metadata" uses "attention backend" before it is defined (section 8). From the setup line I can infer that it means the attention code, FlashAttention 2.
2. UNEXPLAINED: "attention backend"; "metadata (sequence lengths, block tables)" (why attention needs them; fine to infer); "staged block-table writes"; "copy them back to the CPU without waiting for the copy" (what the CPU needs them for: the update step and the API server, inferable); "a few milliseconds per step ... from Python lists" (how long the old way actually took is not given).
3. EXPLAIN BACK: The model runner turns the scheduler's decision into GPU tensors, runs the forward pass and samples. Model Runner V2 keeps each request in a fixed slot whose tokens, computed count and block table live in GPU tables, so each step the CPU sends only the changes. Triton kernels on the GPU then build token ids, positions and the slot mapping (block id × 64 + offset). A step then updates slots, chooses how to launch, prepares inputs and attention metadata, runs the 28 layers and samples, copying the tokens back without waiting. The point is that the CPU must stay ahead of a 25 ms GPU step.
4. QUESTIONS:
   - "if the CPU needed even a few milliseconds per step to rebuild every input from Python lists, the GPU would idle for that long each step". How long does MRV2's CPU work actually take per step on the desk? Section 7 only infers it from a difference.
   - "Each request gets a fixed slot (a row number) when it arrives". Is this the same "slot" as lesson 3's toy server, whose slots reserved a fixed cache length? Here the cache is paged, so what does a slot hold?
5. MISCONCEPTION: That MRV2 changes what is computed, or makes the GPU faster, when its whole point is less CPU work per step.
6. FOLLOW: 4.

---

## 6. CUDA graphs: launching a step without the CPU in the way

The puzzle part of this section is where the lesson lives, and where I struggled most.

1. LOST AT: main line, first at "A piecewise graph records the parts between the attention layers and runs attention itself eagerly between them, so it works for any mix of prompts and next tokens." Why can't attention be in the graph for a mixed step? Presumably because a graph fixes shapes and attention's work depends on each request's lengths, not only on the token count. This is never said. The page also does not say why a full graph would work for decode-only steps of varying context lengths.
   The real stop comes at "Fitting every step ... gives a step's GPU time as 0.099 ms per decoding request, plus 30.0 ms per 512 prompt tokens, plus 24.6 ms once if the step carries any prompt at all". Lesson 3 taught that a decode step costs about the same for 1 and 64 requests, because one 14.14 GB read serves them all. A model that is linear in decoding requests, with an intercept of about 0, contradicts that unless it holds only near a full batch, and that is stated only in the formula's footnote ("batch near full"). The link that would make it click is missing: past about 155 requests the step is compute-bound (lesson 3), and 0.099 ms is the arithmetic per decode token at about 65% of the roof.
   Then "What a request costs, then" quietly assumes that requests a second = 1,000 ÷ GPU ms per request, because the GPU is always busy. That is never written down.
2. UNEXPLAINED: "pads each step up to the nearest recorded size" (the cost of padding?); "35 sizes captured, 1 to 256" (which sizes?); "max_prefill_cudagraph_capture_tokens"; "B200 (data-centre Blackwell)"; "775 steps" (a different window from section 3's 449 + 232, explained only by the threshold); "against the 25.1 ms measured below" (it was measured above, in the graphs table); "Piecewise graphs for prompt steps up to 2,048 tokens" (how this was set); "Triton attention"; "packs the query heads that share a key-value head ... into one tile" ("tile" is undefined; GQA's "7 query heads per key-value head" can be pieced together from lesson 1's 4 key-value heads, but 28 query heads is never stated); in the aside, "a = -0.1 ms" (a negative intercept, unremarked) and "4,128 ... 4,173".
3. EXPLAIN BACK: A CUDA graph records a step's GPU work so the CPU can replay it with one call. vLLM records full graphs for steps of next tokens only (up to 256 requests), piecewise graphs (attention run eagerly) for other steps up to 512 tokens, and runs anything bigger eagerly. On the desk, graphs save about 1 ms per token at 1 user and 1.6 ms per full step at 256. A fitted step model says a step costs 0.099 ms per decoding request, 30 ms per 512 prompt tokens, and a fixed 24.6 ms if it carries any prompt next to a full batch. Each request pays a share of that fixed price, divided by the number of prompts in its step: 4.4 in the closed loop and 1.8 for random arrivals. That predicts 16.4 and 14.5 requests a second against the measured 16.3 and 13.9. The price is not the missing graph: it stays with graphs for every mixed step and with none. It nearly vanishes with Triton's attention, so it likely comes from FlashAttention 2 losing its trick of reading each request's keys and values once for all 7 query heads that share them, whenever a prompt is in the step.
4. QUESTIONS:
   - "random arrivals come one at a time, so prompts land one or two per step" (section 3), which this section's table relies on. Under overload the queue is never empty, so admissions follow finishes, not arrivals. Is the real reason that requests admitted one at a time also finish one at a time, so the staggering keeps itself going? And in the closed loop, that the first wave was admitted four at a time by the budget and every answer has exactly 256 tokens? If so, real traffic with varied answer lengths would drift towards one prompt per step either way.
   - "a single prompt in the step switches that off for every request in it". Why can't the kernel (or vLLM) run the decode rows with the packed path and the prompt separately, for example in two attention calls? And is 24.6 ms the right size? About 256 requests × roughly 640 tokens × 56 KiB is about 9 GB of cache; reading it 6 more times would be about 55 GB, or 33 ms at 1,684 GB/s, which is the right order. The page does not do this check, and I would like it to.
   - "Graphs saved about 1.0 ms per token at 1 user (9%)". hw0 showed a CUDA graph cutting the 0.5B's step from 5.77 to 2.40 ms. Is the 7B's smaller gain only because its step is longer, or does vLLM's eager mode already launch fewer, fused kernels than plain PyTorch?
   - Does the 24.6 ms price exist on a datacenter GPU with FlashAttention 3 or another backend, or is it a desk-only artefact?
5. MISCONCEPTION: That "requests that arrive together pay it together" means bursty traffic is better for users. It raises throughput but makes users queue (lesson 5), and the page does not say so here. A second likely misconception, despite the "Tempting, but wrong", is that a step's time is a plain sum of per-token costs.
6. FOLLOW: 2.

---

## 7. Async scheduling: keeping the GPU busy while the CPU works

1. LOST AT: None in the main line. In the aside: "That time is measured between two CUDA events". "CUDA event" is not defined anywhere I have read (the same term reappears in the main line of section 9).
2. UNEXPLAINED: "keeps at most two steps in flight" (why two?); "unless a feature in use does not support it" (which features?); "CUDA events" (aside); "placeholder" is explained; "the CPU's share is the difference, not measured directly" (figure caption).
3. EXPLAIN BACK: Without async scheduling, each turn waits for the GPU's tokens before the CPU updates and schedules again, so the GPU idles during the CPU's work. With it, the engine schedules step N+1 while the GPU runs step N. It counts each running request as having one more placeholder token, and the model runner takes the real token from step N's output on the GPU. The price is one wasted token for a request that ends on an end or stop token, but not for one that ends at max_tokens, which is known in advance. On the desk, turning it off cost 4% at 1 user, 7% of output at 64 users and 5% at 256.
4. QUESTIONS:
   - "at 64 users output fell ... (7% fewer), and at 256 users ... (5% fewer)". Why is the loss largest at 64 rather than growing with the CPU's work at 256?
   - "A request whose step-1 token is its end token ... step 2 computes one token for it that is thrown away." What about a stop string, which is checked later in the API server (section 1)? How many extra tokens does that waste, and can a thrown-away token ever reach the user?
   - "The CPU's work per step is a small share of a 10 to 25 ms step on this card". So is async scheduling mainly for fast datacenter GPUs and small models? How much does it buy on an H100?
5. MISCONCEPTION: That the placeholder means the model guesses the next token. It is only a count; the real token is taken from the GPU before step 2 runs.
6. FOLLOW: 5.

---

## 8. The knobs that matter: which settings change the numbers, and how to check each

1. LOST AT: main line: "The world measured vLLM's three attention backends on the desk: at 256 users FlashAttention 2, the one vLLM picks, gave 4,118 output tokens a second". Here the page hands me three numbers for the same default setup at 256 users: 4,118 (the world's backend runs), 4,128 (the world's sweep, section 6's aside and lesson 3's summary) and 4,173 (this lesson's). The parenthetical explains 4,173 but not 4,118 against 4,128, and "the world" is still undefined. I stopped to work out whether these are different experiments.
2. UNEXPLAINED: "the A100 and the GB10 are kept on the small defaults" (GB10 unknown; why they are exceptions is not said); "-cc '{"cudagraph_mode": ...}'" (what -cc is); "vllm:num_requests_running", "vllm:prefix_cache_hits" (metric names before section 9 introduces /metrics); "FlashInfer" (another backend, inferable); "--max-model-len ... (from the model)" (from config.json, presumably); "unset means 1.0 in 0.35" (surprising, and the risk is not stated); "fp8 ... (lesson 8)" (lesson 4 named the fp8 KV cache, fine).
3. EXPLAIN BACK: About a dozen of vLLM's start-up settings decide this course's numbers, and many defaults depend on the card. The request cap and token budget are 256 and 2,048 under 70 GiB, 1,024 and 8,192 from 70 GiB, and 1,024 and 16,384 from 160 GiB, so the same command is a different engine on another card. The table gives each knob's value on the desk, what it trades, and how to read the real value from the start-up log, the step log or /metrics. The default attention backend was not the fastest here: Triton gave about 12% more throughput at 256 users, mostly because it barely pays the mixed-step price. The rule is to check values on the server you run rather than copy a guide.
4. QUESTIONS:
   - "vLLM's choice is made for the many cards it supports". If Triton is 12% faster here and needs no rebuild (section 10), why does vLLM pick FlashAttention 2 on this card? Is Triton worse somewhere else, for example in long-context decode?
   - "on a card of 70 GiB or more ... 1,024 and 8,192". Why scale the token budget with memory rather than with compute speed, given that the budget's cost is the length of a step?
   - "--gpu-memory-utilization 0.9 (pinned; unset means 1.0 in 0.35)". Why did the course pin 0.9, and what breaks at 1.0?
5. MISCONCEPTION: That the knob table lists vLLM's recommended values rather than what this card happens to get.
6. FOLLOW: 3.

---

## 9. Metrics that diagnose: which number tells you what is wrong?

1. LOST AT: main line: "to turn the first token's log-probability into text it asks the tokenizer which character marks a leading space, and the first time it asks, the tokenizer serialises itself whole to JSON to read it". What a "leading-space marker" is (a tokenizer's special character for a token that begins with a space?), and why converting a log-probability needs it, are not explained. I can accept it as a quirk, but I could not explain why it happens.
2. UNEXPLAINED: "CUDA events" (main line here); "leading space"; "serialises itself whole to JSON"; "the chat route" (aside); "the change in its vllm:time_to_first_token_seconds histogram's sum per request" (aside, understandable); "Prometheus" is explained.
3. EXPLAIN BACK: vLLM publishes gauges (values now, such as requests running or waiting and cache use) and histograms (counts in buckets of TTFT, queue time and time between tokens) at /metrics. With the iteration flag it also logs every step's mix and GPU time. A symptom table maps slow first tokens, mid-stream stalls, high time per token, bursty tokens and client-only delays to the metric and cause to check. The 85 ms puzzle is the API server, on the first log-probability request, finding the tokenizer's leading-space marker by serialising the tokenizer once (79 ms). That happens after vLLM's TTFT has stamped the first token, so only the client sees it. vLLM's TTFT runs from the API server receiving the request to the API server receiving the first token, and leaves out the network and the API server's later work.
4. QUESTIONS:
   - "it asks the tokenizer which character marks a leading space". Why does turning a log-probability into text need this, when ordinary detokenization (lesson 2) apparently does not?
   - "warm-up requests absorb it". Is this a bug vLLM would fix, and are there other one-off first-time costs (first long prompt, first grammar) that warm-up must cover?
   - "on the desk the log did not slow the server". Would a per-step log line still be free at thousands of steps a second on a fast GPU?
5. MISCONCEPTION: That vllm:time_to_first_token_seconds is the user's TTFT. The "Tempting, but wrong" covers it well.
6. FOLLOW: 4.

---

## 10. Kernels on new hardware: why the engine would not run on this card

1. LOST AT: main line, in the table: "Shipped as sm_80 machine code plus PTX from CUDA 13.2; on sm_120 the driver (590.48, CUDA 13.1) must compile the PTX". Why can't sm_80 machine code run on an sm_120 card? The page implies that machine code is tied to one generation but never says that newer cards cannot run older machine code. Right after: "Rebuild the three kernel libraries". The table names two (FlashAttention 2, Marlin), so which is the third?
2. UNEXPLAINED: "Marlin (int4) kernels" (what Marlin is, what int4 is, and why a bf16 model loads them); "the three kernel libraries"; "CUDA 13.0's compiler" (why 13.0 and not 13.1); "GCC >= 13", "DeepGEMM"; "runtime library", "handles", "linked ... to the system's old CUDA 11.5 runtime library"; "CUDA_HOME"; "a fresh kernel cache"; "cuobjdump --list-elf", "strings"; "driver (590.48, CUDA 13.1)" (how a driver version maps to a CUDA version); "The compiler stack" page (linked, outside my knowledge).
3. EXPLAIN BACK: vLLM's kernels are compiled ahead of time into machine code for particular GPU generations (sm_80, sm_90, sm_100, sm_120), sometimes with PTX that the driver can compile at load time, but only if the driver is at least as new as the compiler that wrote it. On the desk, vLLM 0.35.0 installed but its FlashAttention 2 and Marlin kernels failed: they carried only sm_80 code and PTX from CUDA 13.2, newer than the driver's 13.1. The fix was a rebuild for sm_120 with CUDA 13.0, which needed a gcc check relaxed. FlashInfer failed because it compiled kernels at run time against an old system CUDA, and the fix was a CUDA_HOME per engine. The method: find the layer that refused, compare what the library contains with what the machine has, then rebuild, switch wheels, or use a backend that compiles on the machine, as Triton does.
4. QUESTIONS:
   - "Shipped as sm_80 machine code plus PTX". Why would a wheel built in December 2026 ship no sm_120 code for a consumer card released before it? Is sm_120 left out on purpose (wheel size)?
   - "Whether the kernel is fast on sm_120 is another question." (aside). Did the desk's rebuilt FlashAttention 2 run as fast as a native build would, and could the rebuild itself explain part of FlashAttention 2 losing to Triton in section 8?
   - "a machine whose driver predates CUDA 13.2 meets the desk's first failure". Is upgrading the driver the simpler fix that the desk chose not to use, and why?
5. MISCONCEPTION: That a newer GPU runs any older GPU's machine code, the way a CPU runs old binaries.
6. FOLLOW: 3.

---

## Summary for later

1. LOST AT: None. It restates the sections faithfully.
2. UNEXPLAINED: "a coordinator (several copies)" in the processes formula (never explained); "batch near full" in the step formula is the only place the model's range of validity is stated plainly.
3. EXPLAIN BACK: vLLM is an API server plus an engine core (plus a worker per GPU), whose loop schedules and then runs one step of mixed prompt and decode tokens. The scheduler serves running requests before waiting ones within the budget, the cap and the blocks, and only the scheduler moves cache blocks. MRV2 keeps requests in GPU slots and sends only changes; CUDA graphs and async scheduling hide the CPU, worth a few percent on this card. The throughput puzzle is FlashAttention 2's 24.6 ms fixed price on mixed steps, shared by however many prompts share the step. The logprob puzzle is a one-off tokenizer serialisation that vLLM's TTFT cannot see.
4. QUESTIONS:
   - "bunched prompts share it, prompts arriving one at a time pay it alone". Does that hold once the queue is never empty, and with answers of varied length?
   - "Another engine on the same card makes other choices." Does SGLang pay the same mixed-step price on this card?
5. MISCONCEPTION: That arrival bunching itself is good for an engine, rather than this one kernel's quirk making bunching pay.
6. FOLLOW: 4.

---

## The three places most likely to make a newcomer give up

1. **Section 6, the step model and the per-request cost.** A dense chain of fitted numbers (0.099, 30.0, 24.6, 4.4, 1.8, 60.9, 68.9, 79.9). Their range of validity (near a full batch, compute-bound) is not tied to lesson 3's "one read serves many". The step from GPU ms per request to requests a second is left implicit.
2. **Sections 3 and 6, the causal story of prompts per step.** "Random arrivals come one at a time, so prompts land one or two per step" seems to contradict the page's own statement that at 18 a second the batch stays full with a queue waiting. Once there is a queue, admissions follow finishes. The self-perpetuating staggering (and, for the closed loop, budget-limited waves of about four with identical 256-token answers) is the missing link. Without it the puzzle's answer feels asserted rather than understood.
3. **Section 10, kernels on new hardware.** Driver, compiler, PTX, runtime libraries, Marlin int4, "three libraries", CUDA_HOME, handles: many layers, each named once, for a reader who has never built a CUDA library.

(A close fourth: section 8's three throughput numbers for the same default setup, 4,118, 4,128 and 4,173, plus "the world" never being defined.)

## The single change that would help most

In section 6 (with one sentence in section 3), explain why prompts per mixed step differ. Under load a newcomer is admitted only when a running request finishes, so the pattern of finishes repeats the pattern of admissions. The closed loop's first wave was admitted about four at a time (2,048 ÷ 512) and, with every answer exactly 256 tokens, finishes and is replaced in fours. Random arrivals filled the batch one or two at a time and stay staggered. Then say in one line what this means for real traffic with varied answer lengths. Pair it with one sentence noting that the step model holds near a full batch, where a step is compute-bound (lesson 3's 155 requests), and that requests a second = 1,000 ÷ GPU ms per request because the GPU never idles. With those three sentences, the lesson's central answer follows from what the reader already knows.
