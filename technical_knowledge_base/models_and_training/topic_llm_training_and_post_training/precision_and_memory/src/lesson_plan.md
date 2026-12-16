# Lesson 3 plan: Precision and memory: what a training step costs

Course row (../../src/course.md): "Why does a model that fits for inference not fit for training, and how do precision and recomputation fix it?" World stage: wren then heron (206M): fp32 vs bf16, fp16 underflow and loss scaling, the memory ledger, activation checkpointing, torch.compile. Slogan: "Training memory is weights times four, plus the activations you keep."

Every number comes from `src/measure.py` (outputs in `src/out/`), the world's `numbers.json`, or a source named in the section's sources line.

## Opening
- Where we are: lesson 1 traced one step of wren (the loss, backward, clipping, AdamW, warmup, accumulation) and said in passing that the matrix multiplications ran in bfloat16 and that backward needs results the forward kept; lesson 2 (being built) reads whole runs. Neither said what a step costs in memory and time.
- The question on the world: heron, the world's largest model (205,882,368 weights), takes 0.41 GB in bf16 to run. Training it with the world's own step (batch 64 x 256) peaks at many times that (measured), and at a larger batch it does not fit the 32 GB GPU at all (measured). Where does the memory go, and what can be done?
- End: you can write the memory ledger of any training step, choose a precision and know what it risks, use checkpointing knowingly, and say how much of the GPU a step uses.
- Core ideas (7): floating-point formats; mixed precision with master weights; loss scaling; the memory ledger (model states); activation memory; activation checkpointing; model FLOPs utilisation (MFU).
- You need: lesson 1 (the step), lesson 0; a PyTorch training loop.

## Sections
1. **Floating-point formats: what does a 16-bit number lose?** Definition: a float stores a sign, an exponent (range) and a mantissa (precision); fp32 8/23, bf16 8/7, fp16 5/10. Worked: pi in each; spacing near 0.02 and near 1; 70,000 overflows fp16. Plain: bf16 keeps fp32's range and throws away digits; fp16 keeps more digits and loses range. TF32 in a clause (tensor cores' fp32 matmul with 10 mantissa bits; the world turns it off). Wrong idea: "16-bit halves accuracy". Check: which format can store 1e-8? Figure: bit layouts and number lines (static).
2. **Mixed precision and master weights: which numbers can be 16-bit?** Worked: a weight of 0.02 plus a move of 3e-5 (wren's late AdamW move at the cosine's tail) is lost in bf16 (spacing 1.2e-4). Run: wren 3,000 steps in fp32, bf16 autocast (the world), pure bf16 (weights and Adam states in bf16): curves and held-out losses; share of weights a step leaves unchanged in pure bf16. Plain: compute in 16 bits, keep the weights and their updates in 32. Autocast's lists (matmuls bf16, softmax/loss/norms fp32). Speed: wren and heron fp32 vs bf16 tokens/s. At scale: Llama 3 / DeepSeek-V3 bf16 with fp32 master.
3. **Loss scaling: why fp16 training needs it** Worked: a logit gradient at birth is about (1/4160)/16384 = 1.5e-8, below fp16's smallest number 6e-8, so it becomes 0: measured share of logit gradients zeroed at wren's first step and on robin-base. Fix: multiply the loss by S (2^16), divide the gradients by S before the step; dynamic scaling skips steps with inf. Runs: fp16 without and with GradScaler. Plain: bf16 has the range so needs no scaling. Code: GradScaler 5 lines.
4. **The memory ledger: model states** Definition. Worked: heron fp32 weights 824 MB; after step: weights, grads, m, v = 16 bytes per weight (measured). Inference vs training. Also bf16 pure halves it (8 bytes). Mixed precision keeps 16 (autocast) or ZeRO's 16 (2+2+4+4+4) convention.
5. **Activation memory: what the forward pass keeps** Measured saved tensors by kind per layer, logits; formula per layer bytes = c x B x T x d with c measured; why backward needs them; grows with batch; figure: ledger bars wren and heron.
6. **Activation checkpointing: memory against recomputation** keep only each block's input; recompute in backward; measured heron peak and step time; batch sweep figure with 32 GB line.
7. **MFU: how much of the GPU does a step use?** FLOPs per step (counter) / time / 209.5 TFLOPS; wren, robin, heron; matmul ceiling; torch.compile and fused AdamW in a clause each, measured.

## Summary, still broken
- Summary: one sentence, formulas (bytes per weight, activation per layer, MFU), table, core ideas, terms. Pipeline picture with pretrain lit.
- Still broken: heron's states alone are 3.3 GB; a 7B model's are 112 GB: no single GPU holds them. Lesson 4 (scaling laws) asks how big a model to train; lesson 5 splits states over GPUs.

## Advanced
A1 Float formats in full (bits, subnormals, rounding, stochastic rounding, Kahan, TF32 numbers). A2 Autocast's op lists and the bf16 weight cache. A3 Loss scaling in full (dynamic scaler algorithm, skipped steps, scale trajectory). A4 Byte conventions (16, 18, 20; ZeRO's counting; 8-bit Adam). A5 Activation formula per tensor (our 38 vs Korthikanti's 34 + 5as/h; FlashAttention removes the s^2 term). A6 Selective checkpointing, offloading. A7 Speed details (compile time, fused, foreach). A8 FP8 training (DeepSeek-V3 detail).

## Terms (where shown, named, defined)
float, sign, exponent, mantissa, range, precision, spacing (ulp), fp32, bf16, fp16, tf32, overflow, underflow, subnormal; mixed precision, autocast, master weights; loss scale S, GradScaler, skipped step; model states, optimizer states, bytes per weight; activations, saved tensors, temporary buffers, peak memory, MiB/GB; activation checkpointing, recomputation; FLOPs, peak FLOP/s, MFU; torch.compile, kernel fusion, fused optimizer.
