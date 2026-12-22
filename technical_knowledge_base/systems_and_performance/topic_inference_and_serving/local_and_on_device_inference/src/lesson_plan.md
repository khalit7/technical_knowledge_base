# Lesson 9 plan: Local inference: llama.cpp, GGUF and one machine

Course plan row 9 (`../../src/course.md`). Question: how do you serve one person on their own machine, and what changes when the GPU is small or absent? Slogan: "On one machine, every token is a trip through memory."

Prerequisite: lesson 8 (Fewer bytes: quantization for serving), which taught codes, scales, groups, bytes per step, the step rule, W4A16, and quality on a served model. Next: lesson 10 (speculative decoding).

Ownership: lesson 8 owns quantization for serving on the GPU (bytes per step by format, kernels, fp8, the fp8 cache, quality); this lesson owns the block formats as files (GGUF, Q8_0, Q4_K_M byte by byte), llama.cpp as an engine for one person, and one machine (CPU, GPU, both). The LLM training course's lesson 13 owns how codes and scales are chosen (imatrix in a clause); the C++ course's "Reading llama.cpp" owns llama.cpp's code (ggml graph, planner, CPU threads, repacked kernels); the hardware course owns memory bandwidth (lesson 3), the roofline (lesson 4), PCIe and peer-to-peer (lesson 8).

## Opening
- Where we are: lessons 0 to 8 served the 7B to many users from one RTX 5090 with vLLM; lesson 8 stored the weights in fewer bytes.
- The puzzle, measured on the desk, one user, 128 answer tokens, llama.cpp b13525: the same 7B on the desk's CPU alone (no GPU) in bf16, Q8_0 and Q4_K_M; on the GPU; and with part of the layers on the GPU. The CPU makes a few tokens a second in bf16 and about 13 in 4 bits; the GPU about 300 in 4 bits. Why so far apart, why does a 4-bit file triple the CPU's speed, and why does putting half the model on a fast GPU not double it?
- You will be able to: read a GGUF file's header and a block of weights; say what Q8_0 and Q4_K_M store and how many bytes a step reads; predict a token's time on any machine from bytes and bandwidth, including a model split between GPU and CPU; read llama-server's and Ollama's memory and defaults; place a laptop, a Mac or a phone on the same rule.

## Core ideas (headings)
1. GGUF: the model in one file (against safetensors). Instance: the 7B's safetensors shard 1 first bytes (8-byte header length, JSON) and the Q4_K_M GGUF's first bytes (magic, version 3, 339 tensors, metadata count), what the metadata holds (architecture numbers, tokenizer: most of the header bytes; chat template), tensor table with shapes stored reversed, data aligned to 32 bytes, memory-mapped. Wrong idea: "a GGUF file is just weights" (it carries tokenizer and template; a wrong template breaks chat). Check: what does a missing chat template cause.
2. Block quantization: Q8_0. A scale per block of 32: 34 bytes, 8.5 bits a weight. Instance: row 0 of blk.14.attn_q in bf16 and Q8_0, the scale d = absmax / 127, codes, error. Formula: w = d x q. Wrong idea: "8-bit file = 8 bits per weight" (8.5).
3. K-quants: Q4_K and the recipe Q4_K_M. Super-block of 256 weights, 8 sub-blocks of 32, each with a 6-bit scale and a 6-bit min, two fp16 super-scales: 144 bytes, 4.5 bits a weight. Instance: the same row in Q4_K, decoded by hand, error larger than Q8_0's. Q4_K_M is a recipe: Q4_K for most matrices, Q6_K for the output layer and half of the V and down projections. Bytes per step: bf16, Q8_0, Q4_K_M (from the file). Quality: link lesson 8 (+0.3% and +2.0% perplexity by llama.cpp's own tool) in a clause.
4. The memory-bandwidth rule on one machine (CPU decode). time per token >= bytes per step / memory bandwidth. Instance: the desk's CPU reads 56 GB/s (measured), the GPU 1,684: 30 times less. Measured CPU tg for the three files against floors; thread sweep (1 thread already near the roof). Prefill on the CPU is arithmetic: pp512 only about 110 to 140 tokens/s, a 512-token prompt takes seconds. Wrong idea: "more threads = faster decode". Check: predict Q4_K_M from Q8_0.
5. Partial offload: layers on the GPU, the rest on the CPU (-ngl). Instance: Q4_K_M with 0 to 28 layers on the GPU; time per token = CPU layers' bytes / CPU bandwidth + GPU layers' bytes / GPU bandwidth + overhead; half on the GPU gives far less than half the time. Prompt: with any GPU visible llama.cpp sends big prompt batches to the GPU (op offload), weights over PCIe. GPU memory used at each count. Wrong idea: "half the layers on the GPU, half the time".
6. A local server: llama-server and Ollama. Memory = weights + KV cache + compute buffers, read from llama-server's start-up log; its default context (the model's 32,768) and slots; one user's TTFT and time per token on GPU and on CPU. Ollama on the same file: its defaults (context, parallel, keep-alive) and the silent prompt truncation measured with a 12,000-token document.
7. Unified memory: Apple silicon and phones (published). One pool shared by CPU and GPU; bandwidth from 120 to 1,228 GB/s; llama.cpp's own table (Llama 2 7B Q4_0 tg128) against the rule; phones: Apple's 3B on-device model at 2 bits (published). The rule predicts them.

## Summary for later
Formulas: bytes per weight of Q8_0 (34/32) and Q4_K (144/256); bytes per step; time per token >= bytes / bandwidth; split time = sum over devices; memory = weights + KV + buffers. Table of machines and files. Terms table.

## What goes to Advanced
The old page whole (measured on an M1 Pro, October 2026, Qwen3 models): formats beyond GGUF (pickle, safetensors detail, MLX, ONNX, conversions, loading), the quantization types measured (KLD ladder), imatrix, llama-server in depth, MLX, Ollama and LM Studio, NVIDIA cards at home and two cards, very low bits, phones and on-device runtimes, interview; plus the File explorer and Fit and speed tabs.

## Terms (where defined)
In `terms.json`.
