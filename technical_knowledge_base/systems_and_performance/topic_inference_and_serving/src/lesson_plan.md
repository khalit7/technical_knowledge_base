# Lesson 0 plan: Topic: inference-and-serving (the course root), 2026-12-20

Course plan: `course.md` (row 0). World: `world/README.md`. Model for shape: the hardware course's lesson 0.

## One number per quantity (decided before writing)
| quantity | value on the page | from |
|---|---|---|
| desk, one user, per output token | 9.73 ms | `vllm.one.tpot_ms.median` (512 random tokens in, 256 out, 3 repeats of 20) |
| desk, one user, first token | 35.1 ms = 1.96 front end + 0.005 queue + 33.1 prefill | `vllm.one.*` and vLLM's histograms |
| desk, one user, end to end | 2,516 ms; 102 tokens/s | `vllm.one.e2e_ms.median`, `vllm.one.out_tok_s` |
| naive (HF generate), per token / first token / end to end | 12.0 ms / 38.6 ms / 3,096 ms; 82.7 tokens/s | `naive.7B.*`, `runs/naive_hf.json` batch1 |
| floor | 8.40 ms = 14.14 GB / 1,684 GB/s | `model.7B.floor_ms` |
| floor / measured | desk 0.86, naive 0.70 | `vllm.floor_fraction_c1`, `naive.7B.floor_fraction` |
| template + tokenize | 0.08 ms | `vllm.one.template_tokenize_ms_client` |
| polar-bear walk-through (content only) | 39 prompt tokens, 359 answer tokens (358 of text plus the end token), first text about 14 ms, last at 3.48 s | `lesson0/out/l0_runs.json` (client times only; per token "about 9.7 ms", 9.67 in the run-details aside) |
| detokenizing | 0.06 ms per token (20 ms over 346 tokens) | the naive server's own timing, l0_runs |
| second user, naive | waits 2.13 s in the queue; first token 2.17 s | l0_runs `two` (B sent 1.0 s after A, both 512 in, 256 out) |
| second user, desk | first token 51 ms; A's per token 9.95 ms, B's 9.84 | l0_runs `two` |
| static batch of 8 | 39% of output slots wasted; finished requests wait 1.30 s on average | `naive.7B.static8.*`, run file |
| static batch of 64 | 45% wasted, 43% of prompt slots padding; 1,086 useful tokens/s against 2,108 for equal lengths; wait 3.73 s | `naive.7B.static64.*`, `naive.7B.uniform64.tok_s` |
| sharing the read | 64 equal requests in 7.77 s against 3.10 s for one: 2,108 against 82.7 tokens/s | `naive_hf.json` uniform64 and batch1 |
| many users on the desk | 102, 384, 1,243, 3,196, 4,128, 4,107 tokens/s at 1, 4, 16, 64, 256, 512 users; per token 9.73, 9.92, 11.7, 18.3, 60.2, 61.0 ms | 1 user: `vllm.one`; others `vllm.sweep.c*` |
| compute at 256 users | 166 TFLOP/s, 75% of 220.7 | `vllm.achieved_tflops_at_best`, `vllm.achieved_fraction_of_matmul` (in an aside) |

## Opening
- Where we are: first lesson; you need a PyTorch forward pass and what a token is; The transformer from zero for the model.
- The puzzle: ask the desk about polar bears; the text streams back in 3.5 s. Every token needs the GPU to read 14.14 GB, 8.40 ms at its memory speed; the desk takes 9.73 ms, a server written the obvious way with generate() 12.0 ms; a second user who asks while the first answer streams waits 2.13 s on that server before anything happens. Where does the time go, and why does the obvious server waste the GPU?
- You will be able to: trace a request part by part and time each; define and measure TTFT, time per output token, end to end, throughput; compute any model's decode floor; explain why one-at-a-time and static batching waste the GPU; state the course's picture.

## The nine core ideas (headings, "Name: the plain question")
1. **The inference server**: what is the desk? Instance: the desk card; `vllm serve`, 35 s to healthy, a curl request; the life of one request as a stepper (seven steps, the world's request timeline lit part by part). Wrong idea: weights loaded per request. At scale: DeepSeek's fleet (226.75 H800 nodes on average, Day 6).
2. **Tokenization and the chat template**: what does the model actually receive? Instance: the polar-bear message, the template text with its default system message, 39 token pieces; 0.08 ms. Wrong idea: a token is a word. Link SFT lesson for templates.
3. **Prefill and time to first token**: why does the first token come first? Instance: 512 tokens, 35.1 ms = 1.96 + 0.005 + 33.1; naive 38.6 ms; 0.065 ms per prompt token against 9.73 per answer token; why aside: 6.7 TFLOP at 220.7 TFLOP/s is at least 30 ms (lesson 1). At scale: DeepSeek prefill 73.7k tokens/s per node.
4. **Decode and time per output token**: how is the answer produced? Instance: 255 steps, 2,481 ms, 9.73 each; e2e = TTFT + (n - 1) x TPOT = 2,516; the decode loop in PyTorch; stop conditions. Wrong idea: later tokens get slower (flat here; lesson 1). At scale: DeepSeek decode 14.8k tokens/s per node.
5. **Streaming and detokenization**: how does the answer reach the user? Instance: the real SSE events, the arrival strip; detokenizing 0.06 ms per token. Wrong idea: streaming makes the answer faster. Link Protocols streaming.
6. **The memory floor**: why does each token take 9.73 ms? Definition, 14.14 GB / 1,684 GB/s = 8.40 ms; math 0.064 ms; desk 86%, naive 70%; what fills the gap (launch overhead, link hardware lesson 0 and 3; roofline lesson 4). Slogan "A GPU serving one user mostly waits for memory." At scale: Llama 3.1 70B fp8, 14.48 ms on one H200, 1.81 across 8.
7. **Queueing**: what happens when a second user arrives? Instance: two timelines, naive B waits 2.13 s; desk serves both (51 ms first token, 9.95 and 9.84 ms per token): how is lesson 3. Formula: wait = time left for everyone ahead. At scale: MLPerf Server scenario (random arrivals, p99 first token 2 s).
8. **Static batching**: can one read of the weights serve several users? Instance: 64 equal requests 2,108 vs 82.7 tokens/s; real lengths: 45% slots wasted, 1,086 useful; figure of the batch of 8 (39%); finished requests wait 1.30 s (8), 3.73 s (64). Wrong idea: 64 users cost 64 times. At scale: Orca's 36.9x (lesson 3).
9. **Throughput and latency**: what is serving trying to do? Instance: the desk's sweep, 102 to 4,128 tokens/s while per token grows 9.73 to 60.2 ms; the picture. At scale: MLPerf llama2-70b on 8 H200, Offline 34,988, Server 33,072, Interactive 19,424 tokens/s.

## Summary for later
You can now; the puzzle answered; the nine ideas one line each; formulas (TTFT, e2e, floor, throughput); terms table (closed); the request timeline; what is still broken (why the first token is slow and the rest fast, what is kept between steps: lesson 1).

## The course list
Lessons 0 to 13; "coming" for 1, 3, 5, 8, 13 (no link); "being rebuilt" for 2, 4, 6, 7, 9, 10, 11, 12 (linked). Prerequisites noted: lesson 3 also needs hardware lesson 4, lesson 11 LLM training lesson 6.

## Advanced tab
The old Reading tab whole ("the topic's old map, kept whole while the course is built"), each section with "moves to" note, corrections in visible boxes (embedding overcount, 141 conversations, cost conventions, mean against p99, versions, prices, links, child times).

## Terms and symbols (where defined)
inference, serving (opening); server, request, client, HTTP, endpoint, port, OpenAI-compatible API (s1); weights, parameters, bf16 (s1); token, tokenizer, vocabulary, token id, chat template, system message, special token (s2); prefill, forward pass, TTFT (s3); decode, decode step, autoregressive, TPOT, end-to-end latency, end-of-sequence token, max_tokens (s4); streaming, SSE, detokenization (s5); memory bandwidth, memory floor, memory-bound, FLOP, compute-bound (s6); queue, queueing delay (s7); batch, batching, static batching, padding (s8); throughput, latency, latency promise/target (s9).
