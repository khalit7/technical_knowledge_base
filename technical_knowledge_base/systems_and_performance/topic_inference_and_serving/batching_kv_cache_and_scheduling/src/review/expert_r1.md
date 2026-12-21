# Lesson 4 expert review v1 (Reading and Advanced tabs)

My scripts: <review dir>/expert_l4/ (recompute.py, hashcheck.py, pagedcheck.py). CPU only; no GPU, no server started.

## Errors

1. **At scale (section 3):** "with its weights in fp8 (70.6 GB), the remaining memory holds about 6.5 million tokens". 70.6 GB is published.json `llama31_70b_fp8_bf16head_decode_bytes_calc`, the bytes one decode step *reads*. It leaves out the 1.05 B-parameter input table, so the resident weights are 71.6 to 72.66 GB. Correction: (1,128 - 72.66) GB / 163,840 B = 6.44 M tokens, so "about 6.4 million", about 786 users ("about 790" holds). The mirror error is in the Advanced tab: "The step reads 72.66 GB of weights" should be 70.6 GB, because decode does not read the input table. The tabs swap the two figures.
2. **"17% fewer tokens per second"** (Where we are, and section 4): 1 - 3,405.451/4,128.113 = 17.51% (l4.json cap512.loss = 0.17506). Rounded half-up, as l4_numbers does, that is 18%. Write "17.5%" or "18%".
3. **"The vLLM paper measured the same effect in the serving systems of 2023 (FasterTransformer and Orca): only 20.4% to 38.2%"**. Fig. 2 of Kwon et al. (arXiv 2309.06180) shows only Orca (Max), Orca (Pow2) and Orca (Oracle), the authors' own reimplementation, plus vLLM. The Advanced tab's own caption says so. FasterTransformer is not in it. Correction: "in three versions of Orca (OSDI 2022) as the authors reimplemented it".
4. **Preemption is stated too strongly:** "later reads its prompt and the tokens it had already written in again, as one new prefill, to rebuild its cache" (also the Summary and Terms). The desk runs with prefix caching on. `_preempt_request` frees the victim's blocks through `free_blocks`: blocks that have a name go to the back of the free queue and keep it (block_pool.py L812-851). On resume, `num_computed_tokens = 0` and the lookup reuses any of those blocks still cached. Advanced Fig. 5 shows exactly this. Correction: "recomputes whatever of its cache was taken meanwhile; with prefix caching on, its blocks not yet reused are found by name".

## Doubtful but defensible

- "(read from its scheduler code, _preempt_request)": the victim is chosen in `schedule()` (scheduler.py about L937-991: `running[-1]` / `running.pop()`; priority uses `max(key=(priority, arrival_time))`). `_preempt_request` only frees the blocks and puts the request at the front of the queue. Cite `schedule()`.
- The setup says "251 short questions", but each repeat sends 20 requests (1 user) or 128 (16 users), per r_vllm.py. Only the hit-rate aside says so. Put it in the setup.
-- In the toy figure C gets block 0 because the toy's free list is a stack. vLLM would first hand out A's unnamed last block (4). The figure is labelled illustrative.
- Advanced, running example: "room for about 141 per H200" (about 106 GB of cache at 719 MiB each) contradicts section 4's "one H200 has about 54 GB for its cache". The first looks like a per-GPU share under 8-way tensor parallelism, the second a single GPU. State which.
- Advanced: "GH200's NVLink-C2C: 900 GB/s" is bidirectional (450 GB/s each way), set beside PCIe "each way".

## Checked and correct

Recomputed and matching: every chat-workload share and fit (13.3%, 56, 46%/11, 25%, 9.17 blocks, 94.3%, 403, 12.5%); 3,504 and 3,696 blocks and their GiB; the null block (block_pool.py L164; `get_usage` uses blocks - 1), so 291 and 307 (the 308 to 307 flag is right); N - 291 preemptions in every repeat; the pauses and throughput losses; vLLM 0.35 defaults (block 64, utilisation unset, sha256 prefix caching on, 2,048/256 on a 5090); the page's block names, which match vLLM's own `hash_block_tokens`, plus 2,057/32/9 tokens and 0 hits with the date; the prefix table and 93.4%/97.5% hit rates; free-queue order; eviction levels and 57%; the fp8 figures; swap 1.5 ms and offload 4.06 ms; memfd_create missing; FlashAttention 2 (the auto backend). paged_cache.py equals a contiguous cache on CPU, and the toy table matches l4_toy.json. Also checked: 160 KiB/token, 1,128 GB, DeepSeek 56.3%, the check-yourself answers (18.6%, 92), and the Advanced tab's quotes from PagedAttention, Sarathi-Serve and SGLang.
