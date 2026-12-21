# Lesson 6 plan: Inside vLLM: the engine, step by step (2026-12-21)

Course row 6 (`../../src/course.md`): what does a production engine actually do each step, and which knobs matter?
Slogan: "An engine is a scheduler wrapped around a model runner."

## Opening
- Last lessons, one line each: 0 the desk and one request; 1 prefill, decode, the KV cache; 2 the sampler; 3 batching and the
  token budget; 4 the cache in blocks of 64, preemption, prefix caching; 5 chunked prefill, latency targets, open loops.
- What they could not say: every lesson treated vLLM as a box with settings. Two measurements it cannot explain:
  (1) the same 512-in, 256-out requests complete about 16 a second from a closed loop of 256 users, about 14 under random
  arrivals, about 12.7 evenly spaced (lesson 5); (2) the first reply after a start was about 85 ms late, and vLLM's own
  first-token metric did not see it.
- Question: what does the engine do each step, and which of its settings decide numbers like these?
- End state: name each process and what it does; write the loop; say where a request's blocks are allocated, named and
  freed in it; say which steps run as CUDA graphs and what that buys; say what async scheduling overlaps; set and check
  the knobs that matter; read the step log and the metrics; debug a failed install on a new GPU.

## Core ideas (headings, opening list and summary list, in this order)
1. The process split: an API server process and an engine core process (plus one worker process per GPU with more than
   one GPU). Measured: 1 GPU, `python` (API server) + `VLLM::EngineCore`; tensor parallel 2 adds `VLLM::Worker_TP0/1`.
2. The engine loop (busy loop): drain inputs, `step()` = schedule, execute, update_from_output, put outputs. Source lines.
3. The scheduler: no prefill or decode phase; each request is two numbers (tokens it has, tokens computed); running first,
   then waiting, within the token budget and the request cap; preempt the newest when out of blocks. Recorded steps on the
   desk (iteration log): decode-only steps and steps with a prompt piece.
4. The KV cache manager in the loop: where `get_computed_blocks`, `allocate_slots`, `cache_blocks`, `free` are called
   (lesson 4 owns how they work).
5. The model runner (Model Runner V2): one row per request kept across steps, the step's inputs gathered on the GPU, the
   graph chosen, the forward pass, sampling. The only GPU runner since 0.34.
6. CUDA graphs: capture a step's kernel launches once, replay them; FULL for decode-only steps, PIECEWISE (attention left
   out) for mixed steps up to 512 tokens on this card, none above. Measured: eager vs default vs piecewise vs wide
   capture; the step-time split; the answer to puzzle (1).
7. Async scheduling: schedule step N+1 while the GPU runs step N. Measured on/off at 1 and 64 users.
8. The knobs that matter: table, default on the desk, what it trades, how to check (log line or metric); the attention
   backend exhibit (the default is not the fastest here).
9. Metrics that diagnose: /metrics families (gauges from the engine core, histograms from the API server), the step log,
   a symptom table. The answer to puzzle (2): the first logprobs reply pays 80 ms in the API server.
10. Kernels on new hardware: three failures, three causes (PTX newer than the driver; FlashInfer's JIT linking an old
   system CUDA runtime; gcc too old to build), and the fixes, from the world's README.

## Per section (worked instance on the desk; numbers from runs/l6_*.json and the world's numbers.json)
See the page; each section: definition box, worked instance with measured numbers, plain statement, tempting wrong idea,
optional check, "So far ... Next", sources line, an "At scale" box where a sourced one exists.

## Advanced tab
The old page (vLLM v0.31.0 on CPU, Qwen3-0.6B) moved whole, rescoped, with a dated corrections box at its top
(v0.31.0 against 0.35.0: Model Runner V2 the only runner since v0.34.0, so the V1/V2 fallback list and predict are
history; block 16 against 64; gpu_memory_utilization 0.92 against unset; CPU numbers do not transfer).

## Terms and symbols (defined where first used)
API server, engine core, worker, process, ZeroMQ, busy loop, step, schedule(), update_from_output(), token budget,
max_num_seqs, running and waiting queues, num_computed_tokens, preemption, block pool, KV cache manager, model runner,
Model Runner V2, persistent batch (request rows), CUDA graph, capture, replay, kernel launch, eager, FULL, PIECEWISE,
capture size, async scheduling, batch queue, knob, attention backend, /metrics, gauge, counter, histogram, step log,
PTX, JIT, CUDA runtime, logprobs.
