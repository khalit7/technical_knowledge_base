# Lesson 19: plan

Question: who chooses the tile? Slogan: "Let it search, then read its choice." Prerequisites: lessons 18 and 11.

Puzzle: one matmul kernel, two tiles, a factor of 6; torch.compile's softmax has the tile of 8 rows that lesson 18 had to work out. Answer: it tries.

1. A configuration: tile, warps, stages (one program with its numbers; 2,000 configurations).
2. Autotuning: eight tiles, two sizes, two winners; `@triton.autotune`.
3. The kernel torch.compile writes: `TORCH_LOGS=kernel_code`, the lines that matter for program 1; a GPT layer, 27 launches become 19.
4. The first call in six parts; the GPT; the next start.
5. The kept choice: the three candidates, `.best_config`, the longer search.
6. Multiply and add in one step: three digits on paper, nan, two switches, Triton 3.10.
7. A bad choice: small first batches; see it, read it, repair it.

Left to others: reading of the Python, breaks, compiling again, break-even (PyTorch lessons 16, 17); CUDA graphs (lesson 22); own operators (lesson 20); Triton's inner steps (lesson 18, Advanced).
