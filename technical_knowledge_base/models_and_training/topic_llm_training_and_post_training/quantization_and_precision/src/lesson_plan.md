# Lesson 13 plan: Quantization and precision for deployment

Question: how do you store and run the trained model in 8 or 4 bits without breaking it?
Slogan: "Spend the bits where the errors hurt."
Running world: robin-sft (27,435,520 weights; 54.9 MB in bf16). Everything quantized is robin-sft's 48 block linears
(25,165,824 weights, 91.7%); the token table stays bf16 unless a row says so (it is also the output layer).

## Opening (problem first)
Lesson 3: inference holds 2 bytes per weight. Quantize robin-sft to int4 the obvious way (one scale per matrix): held-out
loss 1.718 to 5.483, word use 0.713 to 0.058, and the dog/ball/happy answer is word salad. The same 4 bits with one scale per
64 weights: 1.737 and 0.699, a normal story. Same bits, the difference is where the scale is spent: that is the lesson.

## Core ideas (7), each a heading by its standard name, definition box first
1. **Quantization: scale and zero point.** q = round(w / s) clamped, w' = q s; symmetric absmax s = max|w| / 7 (int4) or /127
   (int8); round-to-nearest (RTN). Worked: 64 real weights of row 0 of blocks.0.mix.q (rule: first group of the first row of the
   first layer), stepper Fig. 1. Zero point: GELU outputs into blocks.0.ffn.down range from -0.170 to 8.533; symmetric int8 wastes
   the negative half (3 codes used below zero), a zero point halves the step (0.0672 to 0.0341). fp8 (E4M3), fp4 (E2M1)/MXFP4, NF4
   in a clause each; Advanced A1 and A2.
2. **Granularity.** Per tensor / per channel / per group. Fig. 2: the same 64 weights under three scales (zeros 9, 17, 50 of 64;
   error 10%, 22%, 66%). Fig. 3: the sweep (int8 flat; int4 tensor 5.48, channel 1.759, g64 1.737, g16 1.728; int3 tensor 7.28,
   channel 2.78, g64 1.897). Bits per weight 4 + 16/g. Worked rule for "worst matrix": largest max/std (blocks.0.mix.o, 94% zeros
   per tensor). At scale: gpt-oss MXFP4 (groups of 32, 4.25 bits, 120B on one 80 GB GPU).
3. **Measuring the damage.** Held-out loss, KL from the original, top-1 flips, the task score with its noise floor (word use
   0.679 to 0.713 across four seed sets of the unquantized model). Fig. 4. int8 inside the noise; int4 g64 inside; int4 channel at the
   edge; int3 g64 out. Check: is int4 per channel's 0.694 a loss? (inside the floor; loss and KL say yes, small).
4. **Weight-only vs weight-and-activation, and why it is faster.** W4A16 vs W8A8; decoding is memory-bound: the kernel bench
   (tinygemm int4, 4096 x 14336: batch 1 77.1 us bf16 vs 15.8 us int4, 4.9x; crosses at batch 16, int4 7.8x slower at 128).
   Sizes: robin 54.9 MB bf16, 29.8 MB int8, 17.9 MB int4 g64 (14.6 MB if the table is too). KV cache paragraph with robin's int8 /
   int4 KV results. At scale: Llama 3 405B FP8 on one 8-GPU node.
5. **Activation outliers.** robin's activation peaks vs the guest (Qwen2.5-0.5B-Instruct); W8A8 per-tensor static vs per token vs
   SmoothQuant; LLM.int8 quotes (zeroing outlier dims: perplexity +600-1000%). Formula s_j = max|X_j|^a / max|W_j|^(1-a).
6. **GPTQ and AWQ (calibrated post-training quantization).** Fig. 7: GPTQ on four weights (QV.gptq, illustrative inputs). robin
   results at int4 channel, int3 g64, int3 channel; weight error goes up while output error goes down. Why H = 2 X^T X aside.
7. **Quantization-aware training (QAT).** Fake quant in the forward, straight-through estimator in the backward (rd-qt diagram
   kept). robin runs: one SFT epoch with fake int3 g64 / int4 channel, plus a control epoch without; then RTN.

## Summary
Table of settings and results; formulas; terms; pipeline with quant lit; what is still broken: a smaller model, not just smaller
numbers, leads to lesson 14 (distillation).

## Terms (first-use order): see terms.json.

## Numbers and where they come from
out/weights.json, out/noise.json (measure.py weights, noise); out/examples.json (examples.py); out/bench.json (measure.py bench);
out/acts.json, out/guest.json, out/methods.json, out/qat.json. Sources in each section's sources line.

## Advanced
A1 formats in full; A2 block formats on the real layer; A3 GPTQ and AWQ on the real layer; A4 outliers on the real layer and
rotations; A5 QAT in practice and ternary models; A6 FP8 and 4-bit training; A7 serving and names (with the defaults table);
mistakes; A8 sparsity and pruning (new); A9 the runs in full (make_data.py).
