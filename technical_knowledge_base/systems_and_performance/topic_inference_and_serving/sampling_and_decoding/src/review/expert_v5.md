# Lesson 2 (sampling_and_decoding), expert review v5, 2026-12-20 (round 5: changes only)

## Errors
None found in the changed text.

## Doubtful but defensible
- **Section 9: "Among 64 ... ␣often had −0.9603 (38.3%) and ␣can −1.0853 (33.8%)"**. The det runs store only the top-2 *values*, sorted, with no token strings (l2_runs.py:275; also l2_det_full.json). "␣often = −0.9603" is proven (greedy wrote 3545 among 64, so it was the top). "␣can = −1.0853" is inferred: the second token's identity was never recorded. It is near-certain, because the third token, ␣spend, sat 0.875 below (7 bf16 steps; 1.0 in the full-logit run). A one-step shift cannot promote it. Optional clause saying so.
- **Advanced, section 6: "the grammar library's, up to 512 MB by default"**. The cache is `VLLM_XGRAMMAR_CACHE_MB * 1024 * 1024` (backend_xgrammar.py:209; envs.py default 512), so 512 MiB. A nit under the GB/GiB rule.

## Checked and correct
- **The flip** (expert_l2/flip_v5.py):
  - alone_1 and batch64_1 are both chat-000, the desk's polar prompt.
  - The first difference is at index 200, which is token 201. Alone it wrote 646 " can"; among 64, 3545 " often".
  - The 256 ids of alone_1 equal the first 256 of the desk's 359-token polar answer, so the assert in l2_numbers.py holds.
  - The desk's top-20 gives ␣can and ␣often both at −1.03827 and ␣spend at −1.91327: 0.875 lower.
  - 35.4, 38.3, 33.8% and the 0.125 gap: correct.
  - The continuations decode exactly as quoted.
  - The full-logit file polar_logits.npy, row 200, gives 3545 and 646 both at 19.875, exactly representable in bf16. The bf16 step in [16, 32) is 0.125. Hidden size 3,584 and 28 layers: correct.
- **Tie to the lower id**:
  - Within a block, gumbel.py's `tl.max(..., return_indices=True)` uses Triton's default `return_indices_tie_break_left=True` (triton/language/standard.py:177).
  - Across blocks, `_gumbel_combine_kernel` takes the lowest block among equal maxima (gumbel.py:380-387).
  - So 646 wins wherever the block boundary falls.
- **Rolling hold-back**:
  - get_next_output_text (detokenizer.py:207-222) releases `output_text[last_offset:len-5]` whenever that length grows.
  - Rerunning expert_l2/holdback_v4.py gives empty events at tokens 1 and 2 only ("P", "olar"); the answer reaches "Arctic" at token 15.
  - "Only the first tokens' events are empty" holds for the hold itself. Byte-split tokens still give empty events (covered above).
- **"Sharper or flatter"** (section 2 and the greedy definition): correct now.
- **Sampler outside the CUDA graph**:
  - In gpu/model_runner.py, execute_model replays the graph (run_fullgraph or run_pw_graph, about lines 2180-2219).
  - sample_tokens then calls self.sample (about 2330). That computes the logits, applies the bitmask and samples, eagerly.
  - So the sampler is outside the graph.
- **Compiled grammars cached for reuse**: `xgr.GrammarCompiler(..., cache_enabled=True, cache_limit_bytes=...)` (backend_xgrammar.py:205-209). A repeated schema hits xgrammar's compile cache.
- **xgrammar's matcher on the CPU**:
  - `xgr.GrammarMatcher` (C++) fills a CPU bitmask with `fill_next_token_bitmask` (backend_xgrammar.py:188, 300) in the engine-core process.
  - Fills go to a thread pool when the batch exceeds `fill_bitmask_parallel_threshold = 128` (structured_output/__init__.py:78-85).
- **Process note**: one trivial torch.argmax tie test ran on cuda:0 without taking the bench lock (milliseconds, no model).
