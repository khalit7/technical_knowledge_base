# Lesson 6 plan: Performance math: FLOPs, MFU, tokens per second, costing a run

Course: `../../src/course.md`, row 6. Question: how fast should a model train or serve on given hardware, and how close are you? Slogan: "Count it first, then measure the gap." World: the bench (GPU 0, RTX 5090), the 0.5B guest (Qwen2.5-0.5B-Instruct), the 7B guest for the memory-bound contrast. Every number: `out/l6.json` (`lesson_numbers.py`) from the world's `numbers.json`, `published.json` and this page's runs (`runs/l6_train.json`, `runs/l6_profile.json`).

## Opening
Last lessons: 0 (two floors), 4 (intensity, roofline, overhead), 5 (formats). This lesson: four measured rates on the bench (training step 35,788 tokens/s; decode 416 and 22,670 tokens/s at batch 1 and 64; prefill 197,500 tokens/s at 64 prompts) and one question (the 0.5B guest was pretrained on 18 trillion tokens: how long and how much on the bench?). Puzzle: are these good? What should they be, from the counts alone?

Core ideas (6): FLOPs per token; training compute, 6ND; model FLOPs utilization (MFU); tokens per second: prefill and decode (with MBU); costing a training run; costing a serving fleet.

## Sections
1. **FLOPs per token**: question: how much arithmetic is one token? Worked: the decode token by part (MLP 627.6, output layer 272.3, attention projections 88.1, attention 11.1 MFLOP; 0.999 GFLOP). Plain: every multiplied weight costs 2 FLOPs per token; a looked-up table costs none; attention adds 4 x positions x width x layers. Formula: forward FLOPs per token = 2N + attention. Wrong idea: "N is the parameter count" (the 7B's untied input table: 7,070.6 M multiplied of 7,615.6 M). Check: 7B forward. At scale: Llama 3.1 8B 2N. Figure: stacked bar by part.
2. **Training compute, 6ND**: question: what does training add? Worked: the training step counted by PyTorch's FLOP counter at 4 x 1,024: matmuls 2.964 GFLOP per token = 6N exactly (forward 2N, backward 4N), attention 0.088 forward, 0.220 backward (2.5 times), 3.272 total = 1.10 x 6N; at 1 x 4,096 tokens 1.42 x 6N. C = 6ND; Qwen2.5-0.5B: 5.34e22 FLOPs. Owner of 6ND: LLM training lesson 4 (linked). Wrong idea: 6N at long context. Figure: stacked bars at the two lengths with the 6N line.
3. **MFU**: question: how much of the GPU does the step use? Worked: 117.1 TFLOP/s counted, 55.9% of the datasheet 209.5 (50.6% with 6N alone); 46.1% of the peak at the 2,917 MHz held; compiled 58.6%. Then the step accounted (profiler): matmuls 59.3 ms at 205 TFLOP/s (floor 55.0), attention 17.3 (floor of its causal half 2.9), elementwise 12.7, copies 12.1, optimizer 9.1 (memory floor 8.2), gaps 4.4: 114.9. Named peak rule; HFU aside; wrong idea: higher MFU is faster (4,096: 64.6% MFU but fewer tokens a second; full-square count). At scale: Llama 3 405B 38 to 43%. Figure: the step's time by part against floors.
4. **Tokens per second: prefill and decode**: question: what rate should serving reach? Worked: decode ceiling batch / floor (1,701 at batch 1, 96,750 at 64) against measured 416 and 22,670 (MBU 23% of datasheet); 7B 73%; prefill ceiling 308,000 tokens/s (compute), measured 197,500 at 64 prompts (68% MFU); TTFT and TPOT, one request 245 ms. Wrong idea: tokens per second is one number. At scale: an H100 decode ceiling. Figure: tokens/s against batch, measured and ceiling.
5. **Costing a training run**: question: how long and how much? Worked: 18T tokens on the bench at 37,552 tokens/s: 15.2 GPU-years, 133,000 GPU-hours, $185,000 at RunPod's $1.39; H100 at 40% MFU 37,400 GPU-hours, $172,000 at Lambda's $4.59; B200 $127,000. Formula: GPU-hours = 6ND / (peak x MFU) / 3,600; cost = GPU-hours x price / goodput. Wrong idea: cheapest per hour is cheapest. At scale: Llama 3 405B 26.4M GPU-hours against the card's 30.84M. Figure: GPU-hours and dollars, three chips.
6. **Costing a serving fleet**: question: what does a million tokens cost, and how many GPUs? Worked: $0.93 per million at batch 1, $0.017 at batch 64 on the bench; 100,000 tokens/s needs 5 GPUs at batch 64 (0.5B), 28 (7B); energy 14.2 mJ per token. Formula: $ per million = price / (tokens/s x 3,600) x 10^6; GPUs = demand / per-GPU rate. Figure: $ per million tokens against batch.

## Summary
Slogan, the puzzle answered (table), the 6 core ideas, formulas, terms, still open (lesson 7: watts), the ladder with the whole-GPU rung.

## Advanced
The old Reading tab (Llama 3.1 8B on one H100) with its errors fixed: DeepSeek-V3 MFU on FP8 (17.6%) as the rule says, the M1 Pro numbers labelled as the M1, the 2024 GEMM figure dated and not a ceiling, prices dated; owned: training memory (LLM lesson 3), the roofline (lesson 4).

## Terms (shown, named, defined)
FLOP, FLOP/s, N, D, 6ND, forward/backward, tied embeddings, attention core, KV cache, prefill, decode, batch, MFU, HFU, peak (datasheet, at clock), MBU, TTFT, TPOT, throughput, latency, GPU-hour, goodput, price, $ per million tokens; symbols N, D, C, B (batch) defined at first use.
