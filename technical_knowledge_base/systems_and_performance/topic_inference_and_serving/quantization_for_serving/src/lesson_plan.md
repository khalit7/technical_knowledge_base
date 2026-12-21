# Lesson 8 plan: Fewer bytes: quantization for serving

Course: `../../src/course.md`, row 8. World: `../../src/world/README.md` (the desk: Qwen2.5-7B-Instruct, vLLM 0.35.0 with the
rebuilt kernels, one RTX 5090, FlashAttention 2 unless a row says otherwise). Every number comes from `runs/` (this page's
scripts in `code/`) or the world's `numbers.json`, filled into the page by `code/q8_numbers.py`.

**The plan's figures were the probe's (2026-12-19: Triton attention, the stock venv where Marlin could not run): 5.67 ms
for fp8 and 11.0 ms for vLLM's 4-bit fallback. The page re-measures everything on the desk with 3 repeats and says so in
Advanced.** On the desk Marlin runs, so AWQ is faster than bf16; the fallback is forced with `--linear-backend triton`
to show the same file under a weaker kernel, which is what a stock install on this driver is left with (lesson 6).

## The question
Why do fewer bits make tokens faster, and when do they not? Motto: "Halve the bytes, halve the step, if the kernel keeps up."

## Opening (the puzzle, measured)
Last lessons: every decode step reads all 14.14 GB of the 7B's multiplied weights (floor 8.40 ms, desk 9.73 ms); batching
shares the read until arithmetic binds (4,128 tokens/s at 256 users); the cache room (236,544 tokens) bounds long requests;
lesson 7: two engines, same weight read. This lesson changes the bytes.
Puzzle: the same 7B four ways, one user (512 in, 256 out): bf16, fp8, AWQ int4 with vLLM's kernel, the same AWQ file with
the Triton kernel; then at 256 users. fp8 nearly halves the step and lifts 256 users by about 1.5x; AWQ is faster still
for one user but no faster than bf16 at 256 users; the same AWQ file under another kernel is slower than bf16.

## Core ideas (headings)
1. **Weight quantization: fewer bytes per step.** Def: weights stored as short integer or float codes with a scale shared
   by many weights; the step multiplies code x scale. Worked: bytes per step from the files (`q8_bytes.json`): bf16
   14.14 GB, fp8 7.62 GB, AWQ 4.48 GB (codes 3.26, scales and zeros 0.13, output layer 1.09 kept 16-bit), floors 8.40,
   4.52, 2.66 ms. Formula floor = bytes / 1,684 GB/s. Tempting wrong: "4 bits is 4 times faster": the output layer and
   the fixed cost stay. Check: Q4_K_M's 4.37 GB floor. At scale: Llama 3.1 70B fp8 on an H200 (published.json).
2. **The step rule after quantization (the kernel keeps up).** Def: step = new floor + the engine's fixed cost (attention,
   the cache read, norms, sampling, launches, about 1.3 ms here). Worked: bf16 8.40 + c, fp8 4.52 + c, AWQ (Marlin)
   2.66 + c, measured at 1 user; each format's fraction of its floor. Slogan here.
3. **Weight-only 4-bit (W4A16) and its kernel.** Def: 4-bit weights unpacked to 16-bit inside the matrix multiply, 16-bit
   activations. Worked: one AWQ file, Marlin against the Triton W4A16 kernel (from the log), at 1 user; the Triton kernel's
   grid at one token (its source: MI300 tiles, no split along K, N/64 programs for 170 SMs); llama.cpp Q4_K_M as a second
   witness (different engine, file, output layer, tool: named). Wrong idea: "the format decides the speed".
4. **Weight-and-activation quantization (W8A8): the compute roof moves.** Def: weights and activations both 8-bit, the
   multiply on the fp8 tensor cores. Worked: 256 users: bf16 4,128, fp8, AWQ; the hardware course's fp8 matmul rate;
   KV room 351k against 236,544 tokens. Wrong idea: "fewer bytes always helps at any batch".
5. **KV cache quantization (fp8 KV cache).** Def: keys and values stored in 1 byte with a scale. Worked: 64 users with
   4,096-token prompts need 278,528 tokens of room; bf16 room 236,544, only 56 run at once; fp8 cache (FlashInfer, because
   FlashAttention 2 refuses an fp8 cache on this card, error quoted) against bf16 on FlashInfer: room, running, throughput.
6. **Measuring the damage on a served model.** Def: the same fixed text and tasks through each served configuration:
   perplexity, top-1 agreement with bf16, the edit task (word differences per 100 words against the original), 300
   multiplications; the noise floor (bf16 on two backends, eval twice). llama.cpp's own perplexity tool for the GGUFs.
   Why quality drops: link the training course lesson 13.

## Summary for later
You can now; the 6 core ideas; formulas (floor, step rule, room); the table of settings (bytes, floor, 1 user, 256
users, room, quality, when to use); what is still broken: every step still makes one token per user; lesson 9 (local,
llama.cpp, GGUF) and lesson 10 (speculation: several tokens per read).

## Advanced
A1 every run (sweeps, long, quality) in full; A2 bytes tensor by tensor; A3 how vLLM picks the linear kernel (source);
A4 the probe's earlier figures and why they differ; A5 llama.cpp's runs; A6 what was not measured (GPTQ, NVFP4, calibrated
KV scales).

## Terms and symbols (shown, named, defined)
quantization, code, scale, zero point, group (of 128), fp8 (e4m3), int4, W8A8, W4A16, dequantize, kernel, Marlin,
Triton, Cutlass, tensor core, compute roof, per-tensor and per-token scales, dynamic, KV cache dtype, perplexity,
top-1 agreement, noise floor, GGUF, Q4_K_M, Q8_0, AWQ, GPTQ (named, linked), floor, fixed cost.
