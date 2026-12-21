# Cold read, lesson 6 (inside vLLM), text v6

Reader: an ML engineer who knows the hardware course's lesson 0 and inference lessons 0 to 5 only through their summaries.

## Opening (Where we are, the puzzle, setup, core ideas)

1. LOST AT: None in the main line that stops me. The slowest sentence is in the puzzle: "Requests arriving at random, 18 a second on average (more than the desk serves, so a queue builds and the batch fills), get 14.0 requests finished a second while the batch is full (lesson 5's "about 14" is the same kind of number, from the middle of longer runs of random arrivals; the closed loop's is a whole run)." I can read it, but I have to stop and work out why one number is "while the batch is full" and the other is "a whole run", and whether the two can be compared at all. Main line.
2. UNEXPLAINED: "FlashAttention 2" (only "the attention code vLLM picks on this card": I do not know what makes it different from plain attention); "the world" in the setup aside is defined there, fine; "its GPU code rebuilt for this card" (a forward reference to section 11, acceptable); "Transformers backend" (aside; it explains itself). Nothing else.
3. EXPLAIN BACK: The desk is the 7B in bf16 on vLLM 0.35.0 on one RTX 5090. The same requests give 16.3 answers a second from a closed loop of 256 users and only 14.0 a second from random arrivals at 18 a second with the batch full, though the GPU is busy in both. Lesson 5 already found that steps carrying prompts cost extra; this lesson looks inside the engine for where that cost comes from. A second puzzle: the first request asking for log-probabilities after a start arrives about 85 ms late, and vLLM's own TTFT does not see it.
4. QUESTIONS:
   - "get 14.0 requests finished a second while the batch is full ... the closed loop's is a whole run": is it fair to compare a whole run (with filling and draining) to a batch-full window? Would the closed loop's batch-full window give a different number?
   - "the course's client asks for, one per token, to count exactly how many tokens each streamed piece of text holds": did this 85 ms sit inside earlier lessons' first-request numbers (lesson 5's "about 85 ms" on its first request)?
5. MISCONCEPTION: That the 16.3 against 14.0 gap is about the GPU being idle or the queue, rather than about the work per step (the page does say "always busy", which helps).
6. FOLLOW: 4.

## 1 The process split

1. LOST AT: None in the main line. In the AT SCALE box: "one engine core per data-parallel copy of the model ... plus one coordinator when there are several copies (a process that balances requests across the copies and keeps them stepping together)": "data-parallel copy" is never defined, and why separate copies must "step together" is not said.
2. UNEXPLAINED: "data-parallel copy", "DP" in "A + DP + N", "keeps them stepping together", "H200" (named, never described; a reader can guess "a big data-centre card"), "Threads 55 / 68" (I know what a thread is, but not why the API server needs 55), "--api-server-count" (named only). "28,924 MiB" is explained only indirectly (the aside's "fills its card to the same 0.9 share").
3. EXPLAIN BACK: vLLM runs as separate operating-system processes: an API server that does HTTP, the chat template, tokenizing, detokenizing, stop strings and streaming, and an engine core that runs the scheduling loop and, with one GPU, the model. With several GPUs each GPU gets its own worker process. The split exists so that the GPU never waits for Python: one process runs one thread of Python at a time (the GIL), so front-end work goes to other CPU cores. The processes exchange msgpack messages over ZeroMQ sockets; two threads in the engine core do the sending and receiving so the loop never waits on a socket. With tensor parallel 2 each card holds half the weights and has more cache room (about 3 times the tokens).
4. QUESTIONS:
   - "an engine core with no GPU memory of its own, and two workers": with tensor parallel, how does each step's schedule reach the workers, and does that hop add time to every step?
   - "At high request rates the one API server process can become the bottleneck before the GPU does": at what rate, roughly, on the desk? Was it anywhere near that in lessons 3 and 5?
   - "keeps them stepping together": why do independent copies of a model need to step together at all?
5. MISCONCEPTION: That the two message threads run Python in parallel with the loop. The aside says they mostly wait on sockets and release the lock, but a reader who skips it may think the GIL was beaten.
6. FOLLOW: 4.

## 2 The engine loop

1. LOST AT: None in the main line. The check-yourself answer uses a concept not taught yet: "with the overlap of section 8 (on by default), step 41 was already scheduled while step 40 ran, so it is step 42's" (aside).
2. UNEXPLAINED: "iteration elapsed time" is glossed as GPU time, but why 151.9 ms for this step (six times a decode step) is left to section 7, and nothing says so here; "context" and "generation" are explained.
3. EXPLAIN BACK: The engine core runs an endless loop: drain new requests into the waiting queue, schedule, make sure every scheduled token has a block, run one forward pass, sample a token for every request whose prompt is complete, update requests (end token, stop ids, max_tokens, freeing blocks) and send the new tokens to the API server. A real step at 256 users held 5 prompts or pieces (1,800 tokens) and 248 next tokens, exactly the 2,048 budget, and took 151.9 ms. There is no prefill phase and no decode phase: every step makes the same calls and simply holds a mix chosen by the scheduler.
4. QUESTIONS:
   - "the GPU spent 151.9 ms on it": the 248 decoding users waited 151.9 ms for this token; is this lesson 5's stutter, and how often does it happen at 256 users?
   - "There is no prefill phase and no decode phase": lessons 1 and 5 said prefill is compute-bound and decode memory-bound; does putting them in one step change what each costs? (Section 7 answers yes, but nothing here hints at it.)
5. MISCONCEPTION: "Prefill and decode no longer matter as ideas." The step is uniform in code, but the tokens in it still cost very differently, and section 7 is exactly about that.
6. FOLLOW: 5.

## 3 The scheduler

1. LOST AT: Main line, the sentence under the table: "Counted from the first to the last step with 250 or more requests in it ... so the start and the end of each run are left out (the closed loop's window is not a steady state: aside)." If the window is not a steady state, I do not know whether to trust the 17% and 3.42 it produced, and the main line does not say. Also: when I multiply the table myself (17% × 3.42 = 0.58 prompts a step for the closed loop, 51% × 1.79 = 0.91 for random arrivals), random arrivals read more prompts per step, which looks like the opposite of the puzzle; the main line's "You might expect the run with more mixed steps to read more prompts a second" sentence helps, but only per second, and the steps' lengths are not given here.
2. UNEXPLAINED: "num_tokens_with_spec" and "draft tokens with speculative decoding, lesson 10" (flagged as later, fine); "(L1540)"; "the price (a fixed extra cost each step that carries a prompt pays; section 7)" is a forward definition, acceptable.
3. EXPLAIN BACK: Each request is two numbers, tokens computed and tokens it has, and the scheduler closes the gap within three limits: the 2,048 token budget, the 256 request cap and free blocks. Running requests go first in admission order (preempting the last admitted if blocks run out), then waiting requests in arrival order, but only if nobody was preempted this step, with their prompts cut to what is left of the budget; if one cannot get blocks, nobody behind it is admitted. The step log shows that with the batch full the closed loop puts prompts in 17% of steps, 3.42 prompts' worth each, while random arrivals put them in 51%, 1.79 each. The closed loop's waves come from identical answer lengths: requests admitted together finish together and their users resend together.
4. QUESTIONS:
   - "if there are not enough free blocks for it, admissions stop for this step and everyone behind it waits too": why not skip to a shorter request behind it that would fit? No reason is given.
   - "the closed loop's window is not a steady state": the aside says the window finishes 0.59 requests a step against about one for a full batch that kept running. Is 3.42 from this window then the right number to plug into section 7's steady-state accounting?
   - "the waves are an artefact of identical answer lengths, not traffic to aim for": but section 7 then shows grouped arrivals are cheaper; so should an engine create waves on purpose?
5. MISCONCEPTION: That the closed loop wins because it reads more prompts; it reads fewer mixed steps' worth but packs more prompts into each.
6. FOLLOW: 3.

## 4 The KV cache manager

1. LOST AT: None in the main line; the allocate_slots cell is one very long sentence but readable.
2. UNEXPLAINED: "(a block shared by running requests is counted)" in the free cell is ambiguous (counted once per holder? counted as held?); "a name depends only on the tokens" is clear; nothing else new.
3. EXPLAIN BACK: The KV cache manager, part of the scheduler, owns lesson 4's blocks, free queue, block tables and names. Three calls touch them: get_computed_blocks finds a new prompt's full blocks by name when it is admitted; allocate_slots takes blocks from the front of the free queue for the positions a step will write, and names blocks whose tokens are known before the step runs; free lowers each block's holder count and returns unheld blocks to the free queue (unnamed to the front, named to the back, still findable). The model runner only receives block tables and writes where they point. On the desk the cache stayed at a median 64% at 256 users, so nobody was preempted.
4. QUESTIONS:
   - "names every block that this step will fill with tokens already known, before the step runs": could another request admitted in the same schedule find that block by name before its keys and values have been written?
   - With async scheduling (section 8), a running request's next token is a placeholder when the step is scheduled; is a block ending in a placeholder token named or not?
5. MISCONCEPTION: That freeing a block erases it. The page does say named blocks stay findable, but "free" invites the wrong picture.
6. FOLLOW: 4.

## 5 The model runner (Model Runner V2)

1. LOST AT: None in the main line. The misconception box confuses rather than corrects: "The scheduler holds the requests; the model runner holds the slots, and each step carries only the difference between them." The section just said the runner keeps each request's tokens, computed count and block table in GPU tables, which is a copy of the request; so what exactly is wrong in the tempting sentence, the "own copy" or the "rebuild each step"?
2. UNEXPLAINED: "apply the staged block-table writes" ("staged" not explained); "the attention backend's metadata" (the term "attention backend" appears here first, defined only in sections 7 and 9); "copy them back to the CPU without waiting for the copy" (fine, points to section 8); "asynchronous output and recorded launches" (aside).
3. EXPLAIN BACK: The model runner turns a schedule into GPU tensors, runs the 28 layers and hands scores to the sampler. MRV2, the only runner on NVIDIA GPUs since v0.34.0, gives each request a fixed slot whose tokens, count and block table live in GPU tables, so the CPU sends only changes each step. Small Triton kernels build the step's token ids, positions and slot mapping (each token's cache position, block id × 64 + offset) on the GPU, and the last step's sampled tokens are read where they already are. The point is that the CPU must not spend milliseconds per step rebuilding inputs while the GPU idles.
4. QUESTIONS:
   - "Sending only changes, and building inputs on the GPU, is what lets the CPU stay ahead": how much CPU time did the old V1 runner spend per step, by comparison? Without that number I cannot tell how much this design is worth.
   - "assembled on the GPU by small Triton kernels": each of those is a kernel launch too; are they inside the CUDA graph, or launched eagerly every step?
5. MISCONCEPTION: That "slot" and "slot mapping" are related; the page warns, but a skimmer will still link them.
6. FOLLOW: 4.

## 6 CUDA graphs

1. LOST AT: None in the main line. One tension a careful reader hits: the main line says "on a card where a decode step of the 7B takes 10 to 25 ms, the CPU's launches are a small share", attributing the saving to launches, while the aside says the 1.0 ms saving is "more than the CPU's share of a step ... (about 0.36 ms): likely because a graph also removes the GPU's own short gaps between small kernels". Which is it?
2. UNEXPLAINED: "data-centre Blackwell" (is the RTX 5090 also Blackwell? not said); "max_prefill_cudagraph_capture_tokens" (named, its meaning given); which 35 and 51 sizes are captured; "about 0.36 ms" (aside, from section 8, not yet read).
3. EXPLAIN BACK: A CUDA graph replays recorded GPU work with one CPU call; it is recorded for fixed shapes, so vLLM captures one per size at start-up and pads each step up. A full graph covers the whole pass but only for steps of one-token queries; a piecewise graph leaves attention out and runs it eagerly, so it works for any mix. On the desk the default uses full graphs for next-token-only steps up to 256, piecewise for other steps up to 512 tokens, and eager above. Graphs saved about 1.0 ms per token at 1 user and 1.6 ms per full step at 256 users, small against 10 to 25 ms steps.
4. QUESTIONS:
   - "the hardware course measured about 4.66 µs of CPU per kernel": the hardware course's 0.5B went from 5.77 to 2.40 ms with a graph; is the 7B's small gain only because its steps are longer, or also because vLLM's kernels are fewer and bigger?
   - "Piecewise graphs alone match the default at 1 user": then why is FULL_AND_PIECEWISE the default; is the 0.4 ms at 256 users the whole reason?
   - "Capture: 3 s, 0.37 GiB": does that 0.37 GiB come out of the cache room?
5. MISCONCEPTION: That graphs remove the whole gap between measured step and floor (hardware lesson 0's story); here they are worth about 9% at 1 user.
6. FOLLOW: 4.

## 7 The mixed-step price

1. LOST AT: Main line, the head-packing paragraph: "A decoding request has one query row per head, so the 7 query heads that share a key-value head fit in one tile and read that request's cache once." The jump from "one query row per head" to "7 heads in one tile" needs the idea that the kernel treats the 7 heads as 7 rows of one head, which only the aside says ("turns the 7 heads into 7 query rows of one head"). Next sentence: "By the slopes, that is about 4.5 to 5.4 extra reads of the cache": "the slopes" are not given in the main line (17.6 against 3.9 or 3.3 ms per 100,000 tokens is only in an aside).
2. UNEXPLAINED: "the GPU's fast on-chip memory" (is this the hardware course's L2 cache? the aside later treats L2 as something else); "tile", "one group of GPU threads" (the hardware course gave lanes and SMs, not threads or groups of them); "about -4.5 + 17.6 ms per 100,000 cached tokens" (the notation is ambiguous: −4.5 ms plus 17.6 ms × cached ÷ 100,000); "both from a fit over the logged steps" (the fit includes the price term, so the 0.099 and 30.0 are not costs "on their own" in any measured sense); "Triton attention" (Triton was a language in section 5; here a backend); "FlashAttention 3 and 4" (aside).
3. EXPLAIN BACK: A step that carries any prompt beside a full batch of decoding requests costs more than its decodes plus its prompt: one worked step paid 22.9 ms extra, and over all steps the extra grows with the cache the decoders hold, about 25 ms at this workload, while Triton attention pays under 2.5 ms. The cause is head packing: FlashAttention 2 packs the 7 query heads sharing a key-value head into one tile when every request has one query token, so each decoder's cache is read once; one prompt in the step's single attention call per layer turns packing off for everyone, so each decoder's cache is read up to 7 times. Graphs cannot fix it because attention stays outside piecewise graphs and full graphs need one-token queries. The puzzle: each request costs one full decode step, its prompt, and the price divided by the prompts sharing its step: 62.5 ms in the closed loop (3.42 share), 69.1 at random (1.79), 79.9 evenly spaced (1), which gives 16.0, 14.5 and 12.5 a second against 16.3, 14.0 and 12.7 measured.
4. QUESTIONS:
   - "vLLM makes one attention call per layer for the whole step": why not two calls, decodes packed and prompts apart? The aside says the source gives no reason; this is the obvious fix a learner will ask about.
   - "Why no CUDA graph helps": the price is extra reads of the cache on the GPU, not CPU launches, so is graph coverage even the right question? I would expect "graphs remove launch time, the price is GPU work" as the reason.
   - "Evenly spaced (one prompt a step) ... 79.9": lesson 5 said "a step holding a prompt takes 79 ms against 25 for decodes alone"; is it a coincidence that a request's GPU cost here equals one mixed step's time? (It is not, it is the same sum, but the page does not point it out.)
   - Does this hold on a data-centre GPU? The aside says FlashAttention 3 and 4 pack differently, but not whether the price exists there.
5. MISCONCEPTION: That the prompt itself is slow in a mixed step; it is the decoders' attention that slows (the page says this, once, at the end of a dense paragraph).
   Also an error a reader can catch in the check-yourself answer: "In fours, each pays a quarter of the price: 25.3 + 30.0 + 24.6 ÷ 4 = about 61.5 ms". Four 512-token prompts are 2,048 tokens, but with about 255 decodes only about 1,790 tokens of budget are left, so the four cannot share one step: they span two mixed steps and each pays about half the price (25.3 + 30.0 + 12.3 = 67.6 ms). The conclusion (under 70 ms, the desk keeps up) still holds, but the reasoning contradicts section 3's budget rule. Minor: 24.6 ÷ 1.79 is 13.7, the page says 13.8.
6. FOLLOW: 3.

## 8 Async scheduling

1. LOST AT: None.
2. UNEXPLAINED: "unless a feature in use does not support it" (which features?); "keeps at most two steps in flight" (why two?); "CUDA events" (defined in the aside).
3. EXPLAIN BACK: With async scheduling the engine core schedules step N+1 while the GPU runs step N, so the CPU's per-step work overlaps the GPU's instead of leaving a gap. Because step N's tokens do not exist yet, the scheduler counts a placeholder token and the model runner reads the real token from step N's output on the GPU. The cost is one wasted token for a request that ends on an end or stop token (not for max_tokens, which can be counted ahead). On the desk turning it off cost 4% at 1 user, 7% of output at 64 users and 5% at 256.
4. QUESTIONS:
   - "at 64 users output fell from 3,203 to 2,981 tokens a second (7% fewer), and at 256 users ... (5% fewer)": why is the loss larger at 64 than at 1 or 256? The CPU's work must grow with the batch, but by how much is not said.
   - Section 1 says stop strings are found in the API server, after detokenizing; with steps already in flight, how many wasted tokens does a stop string cost before the engine core hears about it?
5. MISCONCEPTION: The page's own box covers it (two batches at once). Another: that the overlap makes the CPU's time free at any step size; the page says it matters more on faster GPUs, which is right.
6. FOLLOW: 5.

## 9 The knobs that matter

1. LOST AT: None in the main line.
2. UNEXPLAINED: "(pinned; unset means 1.0 in 0.35)" (why the course pins 0.9 is not said, and "1.0" sounds like the whole card); "activations"; "-cc"; "GB10", "DGX Spark" (aside); "lesson 8" (forward, fine); "FlashInfer" is defined in a clause.
3. EXPLAIN BACK: About a dozen start-up settings decide this course's numbers, and their defaults depend on the card: vLLM sets the request cap and token budget by GPU memory (256 and 2,048 under 70 GiB, 1,024 and 8,192 on an H100 or H200). Each knob can be checked on a running server from the start-up log, the step log or /metrics. The default attention backend, FlashAttention 2, was not the fastest on the desk: Triton gave 11.6% more output at 256 users, and section 7's model says removing the price gives about 12.1%.
4. QUESTIONS:
   - "vLLM picks the request cap and the token budget by GPU memory": why memory, when the budget sets how much compute a step holds? A card with more memory need not compute faster.
   - "By section 7's step model, the price accounts for about all of it" but "Triton is also faster at 1 user, where no step mixes prompts and decodes": if Triton is faster even without mixing, how can the price account for all of the 11.6%?
   - "on a given card, measure": is there any downside to switching to Triton, or would I just set it?
5. MISCONCEPTION: That a bigger budget is simply better ("8,192 for optimal throughput"), ignoring the longer stalls of section 2 and lesson 5. The table's trade-off column guards against it.
6. FOLLOW: 4.

## 10 Metrics that diagnose

1. LOST AT: Main line: "to turn the first log-probability into text, vLLM reads the tokenizer's word-start marker once by dumping the whole tokenizer to JSON". What a word-start marker is, and why a log-probability needs text at all, is only in the aside ("each log-probability is returned with its token's text").
2. UNEXPLAINED: "Prometheus's text format", "scrape" (glossed as "the usual format for a monitoring system", enough); "word-start marker" (main line); "the floor of lesson 1" (known).
3. EXPLAIN BACK: vLLM publishes gauges (values now: running, waiting, cache use) and histograms (counts in buckets of TTFT, queue time, time between tokens) at /metrics, and the step log records each step's mix and GPU time. A slow server is read from the outside in: queue metrics for slow first tokens, preemptions and cache use for mid-stream stalls, decode-only step times for slow tokens, mixed steps for bursty tokens, and the client's own times for anything outside the engine core. The late first reply was the API server dumping the whole tokenizer to JSON once (79 ms) to find its word-start marker, after vLLM's TTFT had already been stamped, so its metric could not see it.
4. QUESTIONS:
   - "vLLM's metric stamps the first token when the API server receives it from the engine core": why does vLLM stop the clock there and not when the token is sent to the client?
   - "warm-up requests absorb it": why does vLLM not do this one-time lookup at start-up?
   - "those 79 ms likely delay every other stream once as well": on a busy server, would every stream see a 79 ms gap the first time anyone asks for log-probabilities?
5. MISCONCEPTION: That server-side TTFT can be compared directly with client TTFT; the box addresses it.
6. FOLLOW: 4.

## 11 Kernels on new hardware

1. LOST AT: None in the main line; the table is dense. In the FlashInfer row: "a second copy of CUDA whose handles ... the first does not know": "the first" is which copy? I guessed the pip-installed runtime that PyTorch and vLLM use.
2. UNEXPLAINED: "wheel" (a Python engineer knows it); "DeepGEMM"; "linked them to the system's old CUDA 11.5 runtime" (why FlashInfer chose the system copy is only implied by the fix, CUDA_HOME).
3. EXPLAIN BACK: GPU kernels ship as machine code for particular compute capabilities, which does not run on a newer major generation, and may ship PTX, which the driver compiles at load time only if the driver is at least as new as the compiler that wrote it. vLLM 0.35.0's wheel installed fine but its FlashAttention 2 and Marlin kernels had sm_80 code plus PTX from CUDA 13.2, which the desk's CUDA 13.1 driver refused; the fix was to rebuild three kernel libraries for sm_120 with CUDA 13.0's compiler (with a GCC check relaxed), and FlashInfer needed its own CUDA_HOME and a fresh kernel cache to stop it linking an old CUDA runtime. The method: read which layer refused, check what the library holds against what the machine has, then pick a matching wheel, a rebuild, or a backend that compiles on the machine (Triton worked from the start).
4. QUESTIONS:
   - "its default wheel built with CUDA 13.2 ... the driver (590.48, CUDA 13.1)": if the driver refuses 13.2's PTX, why does the 13.2 runtime library itself work with a 13.1 driver? (The sources name "minor version compatibility", but the page never explains it.)
   - "Machine code does not run on a newer major generation": why not? The rule is stated, not explained.
   - "Whether the kernel is fast on sm_120 is another question": is PTX compiled by the driver slower than machine code built for the card?
5. MISCONCEPTION: That the CUDA version nvidia-smi prints is what is installed for programs to use; the three-layers paragraph helps, but a newcomer will still merge driver and runtime.
6. FOLLOW: 4.

## Summary

Consistent with the sections. "Triton 12% more" rounds section 9's 11.6%; fine.

## The three places most likely to make a newcomer give up

1. Section 7's head-packing paragraph. Tiles, groups of threads, "fast on-chip memory" and the packing trick all arrive in a few sentences, and the key step (the 7 heads become 7 rows of one head) and the "slopes" are only in asides. After it comes the long fits aside, which a learner who tries to verify the 25 ms meets as a wall.
2. Section 3's table and window. "Not a steady state" without saying whether that matters; prompts' worth against requests; and multiplying the table out seems to say random arrivals read more prompts per step. A learner who checks the numbers stalls here.
3. The opening puzzle paragraph. Its first measurement carries three caveats in parentheses (median of 3, lesson 3's 16.1, "the same kind of number ... the closed loop's is a whole run"), which is hard going before anything has been taught. Section 11's table is a close fourth.

## The single change that would help most

Rewrite the head-packing paragraph in section 7's main line as a small worked count: "Packed: for one decoding request, the 7 query heads sharing a key-value head are treated as 7 rows of one query, one tile holds them, and each cache block is loaded once. Unpacked: each head gets its own tile, so the same block is loaded 7 times. FlashAttention 2 chooses packing per call by its longest query, and vLLM makes one call per layer for the whole step, so one prompt unpacks every decoder." Then give the slope arithmetic in one line ("a decode-only step reads the cache once, about 3.4 ms per 100,000 tokens; a mixed step's extra is 17.6, about 5 more reads"). Also fix the "in fours" check-yourself, which ignores the token budget: four 512-token prompts cannot share one step beside a full batch, so each pays about half the price, not a quarter.
