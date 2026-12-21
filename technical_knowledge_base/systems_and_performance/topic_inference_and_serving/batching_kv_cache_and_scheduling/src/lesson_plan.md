# Lesson 4 plan: The KV cache as memory: paging, preemption and prefix caching

Written before any HTML (lesson brief, method step 2). Course plan row 4; world: `../../src/world/README.md`. Rebuilds the
old page "Batching, KV cache and scheduling in depth" in place (same folder, Notion id 3c65c17b0d0d819db53bd2c48909e5b2).

## The question
Where do all those caches live, and what happens when they do not fit? Motto (course plan): "Memory, not compute, decides
how many users fit."

## Opening (puzzle on the desk)
- Last lessons, one clause each: lesson 1 (the KV cache, 56 KiB per token for the 7B; vLLM takes 12.63 GiB of cache room
  at start-up, 236,544 tokens, handed out in 64-token blocks, named only); lesson 3 (batching shares one read of the
  weights; the cap of 256 requests per step; lifting it to 512 let 372 requests run in a cache that holds 292 full-length
  ones, 187 preemptions per run, 17% less throughput).
- The puzzle, three measured facts: (1) the chat workload's real answers on the desk: if each request had reserved room
  for its longest allowed answer (max_tokens 4,096), 57 would fit; the desk's 64 users used a few percent of the cache
  (`runs/l4_chat.json`); (2) with the cap lifted, the 292nd request of 768 tokens is where preemption starts
  (`runs/l4_fit.json`); (3) on the shared prompt workload every request repeats the same 2,048-token system prompt, and
  the first token comes 9.17 times sooner when the engine keeps it (`vllm.prefix.*`).
- At the end: compute how many requests of a given length fit on a card, explain where a cache's memory goes, predict
  when an engine will preempt and what it costs, write a paged cache and a prefix lookup, and say how to lay out prompts
  so they hit the cache.

## Core ideas (headings, in order)
1. **Fragmentation**: memory reserved and not holding tokens. Instance: the chat workload's 256 real prompts and greedy
   answers on the desk (lengths from `runs/l4_chat.json`); contiguous reservation of prompt + max_tokens per request
   against tokens held; share of reserved memory holding tokens; three kinds of waste (reservation, internal, external:
   PagedAttention's names) and the published 20.4 to 38.2% (sources line). Wrong idea: "reserve the average answer".
   Check: what share with max_tokens 1,024.
2. **Paging (the paged KV cache, PagedAttention)**: fixed blocks of 64 tokens, a block table per request, blocks given
   one at a time. OS virtual memory analogy in one clause (Operating systems owns paging; link). Instance: one chat
   request's block table; the waste left is only each request's last block (mean measured on the chat lengths). Code:
   `src/code/paged_cache.py` (the toy's cache in pages, ~30 lines, same interface as the toy's SlotCache). Measured on
   the toy (`runs/l4_toy.json`): same answers token for token; same memory (16,384 positions), slots run 16 at once,
   pages run many more, tokens per second up. Attention reads through the table (kernel owned by lesson 6 and Writing
   kernels). Wrong idea: "scattered blocks make attention slow" (cost not measured here: say so; varlen kernel with
   block tables is what vLLM runs).
3. **KV cache capacity**: how many requests fit = usable blocks / blocks per request. Instance: cap lifted to 512: 3,504
   blocks (vLLM's log), one kept back (vLLM's null block, source), 768-token requests need 12 blocks: 291 fit; measured:
   a wave of N requests of 768 tokens: preemptions = N - 291. The default room (3,696 blocks, 308 requests) cannot be
   reached at the default cap of 256 (a bigger cap shrinks the cache: lesson 3's aside). Chat lengths: mean blocks per
   chat request, so how many chat requests fit. Slogan. At scale: Llama 3.1 70B fp8 on 8 x H200 (calculated from
   published.json numbers).
4. **Preemption by recompute**: when a running request needs a block and none is free, vLLM takes every block of the
   most recently admitted request, puts it at the front of the queue, and later recomputes its cache (prompt plus answer
   so far). Instance: the fit waves past 291 (preempted requests' longest gap, wave time); the world's cap-512 closed loop
   (187 preemptions, 3,405 against 4,128 tokens/s, longest gap 9.7 s). Thrashing named. Why recompute and not swap:
   aside (PCIe numbers from hardware lesson 8, vLLM 0.35 has no swap mode, PagedAttention section 7.3). fp8 cache: aside
   with `runs/l4_fp8.json`. Wrong idea: "preemption loses the answer" (the tokens already streamed are kept).
5. **Prefix caching**: full blocks named by a hash chain (parent hash, the block's tokens, extra keys), looked up from
   the first block, stopping at the first miss and one token short of the prompt. Instance: the shared prompt workload:
   the blocks of two questions (hash chain script `src/code/prefix_hash.py` with the 7B's tokenizer: how many full blocks
   are shared); measured: first token 142 -> 15.5 ms at 1 user (9.17x), 536 -> 62.2 ms at 16 users, requests per second
   6.58 -> 37.3 (5.67x); hit rate 0.93 and 0.98 explained. Code: the hash chain in ~12 lines. Wrong idea: "the cache
   matches text": token-exact, block-aligned, a change near the start misses everything after it. Radix tree previewed
   (lesson 7). At scale: DeepSeek's 56.3% of input tokens from the on-disk cache (published.json ds_day6).
6. **Eviction**: cached blocks no request holds stay until an allocation needs room; vLLM takes them least recently used
   first, a request's tail before its head. Instance: `runs/l4_evict.json`: question A cold, B hit, a filler wave that
   allocates more blocks than the cache holds, C misses again. Aside: a second tier in CPU memory (`--kv-offloading-size`),
   measured C. Policies compared on real traces: Advanced (the old page's Mooncake replays).

## Summary for later
Six ideas, one line each; formulas (share used, blocks per request, requests that fit, last-block waste, hash chain);
the puzzle answered; terms; the request timeline (world figure) with prefill and queue lit; what is still broken: a long
document's prefill stalls everyone's tokens, and how to measure latency honestly (lesson 5).

## Advanced
The older page's material, kept whole and corrected where its engine versions or numbers are stale (vLLM v0.31 block 16
against 0.35's 64): the three-request paging stepper (illustrative), PagedAttention's figure, waste on Mooncake's real
lengths, block size choice, copy-on-write, freed blocks not cleared (Cloudflare), vLLM's prefix rules with source
lines, the eviction replays and the hit-rate-against-size chart, Mooncake reproductions, offload tiers (calculator, host
tier on real traffic, llama-server measurements, systems table), preemption rules of three engines and admission against
mode, compressed caches in a paged engine (owned here, OWNERS), tuning knobs. Scheduling material lesson 5 will own
(chunked prefill, queue policies, SLOs) stays here in Advanced until lesson 5 is built; continuous batching on the old
simulator is owned by lesson 3 (linked) and its simulated scenes kept here.

## Terms and symbols (shown, named, defined)
KV cache, cache room, block (64 tokens), block table, free list, fragmentation (reservation, internal, external),
contiguous allocation, paging, PagedAttention, null block, capacity, preemption, recompute, swap, thrashing, prefix,
prefix caching, hash, hash chain, cache hit, hit rate, reference count, copy-on-write, eviction, LRU, offloading, CPU
tier, fp8 KV cache, radix tree. Symbols: none new beyond counts written in words; "max_tokens" as vLLM's request field.

## Decisions made while building (2026-12-20)
- Capacity is shown at the cap of 512, where the room is 3,504 blocks (224,256 tokens): 291 requests of 768 tokens fit, measured exactly (preemptions = N - 291 from 292 to 384). The default room's 307 (lesson 1: 308) cannot be reached at the cap of 256, and a larger cap shrinks the room; the page says both.
- Preemption is priced against the wave of 291, not 256: from 256 to 280 requests the time per token rises 23.4 to 28.3 ms with no preemption (cause not measured, said so).
- Eviction: the cache-use gauge peaked at 57% while C missed; a filler sweep (128 to 256 requests) put the threshold between 3,712 and 3,840 blocks handed out, about one room. The CPU tier was not measured: the server does not start (`os.memfd_create` missing in this Python build).
- fp8 KV is an aside of section 4, measured (vLLM chose FlashInfer for it; said so); lesson 8 owns quantization.
- The toy's paged cache (`code/paged_cache.py`, `code/paged_engine.py`) gave identical answers without preemption; with all 256 chat prompts in 192 MiB, 1.6x the tokens per second of 16 slots, with 488 preemptions; 185 of 256 answers changed length (cause not measured).
- The old Reading moved whole to Advanced with a corrections box; chunked prefill and policies stay there until lesson 5 exists.
