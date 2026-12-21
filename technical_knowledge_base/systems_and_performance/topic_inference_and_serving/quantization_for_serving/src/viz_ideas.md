# Visual ideas: lesson 8, Fewer bytes: quantization for serving

Central question: why do fewer bits make tokens faster, and when do they not?

| # | Idea | Placement | Kind | Status |
|---|---|---|---|---|
| Q1 | The puzzle: one user's ms per token and 256 users' tokens a second, four stored forms of the 7B | Opening | static bars (measured) | built |
| Q2 | One real group of 128 weights: bf16 values, 4-bit codes, scale and zero point, one weight recovered | Section 1 | static diagram (real weights, plain rounding) | built |
| Q3 | GB read per decode step, stacked (codes, scales and zero points, 16-bit output layer), with the floor | Section 1 | static stacked bars | built |
| Q4 | One user's decode step split by the profiler (layer multiplies, output layer, attention, fp8 conversion, other kernels, between kernels) with each format's floor | Section 2 | static stacked bars (measured) | built |
| Q5 | GB/s of each layer matrix, Marlin against Triton, against the card's bandwidth | Section 3 | grouped bars (measured) | built |
| Q6 | Tokens a second against users, four formats: the crossover where 4-bit stops leading | Section 4 | line chart (world latencyLoad) | built |
| Q7 | 64 long users: cache room against the load's need, requests running, tokens a second, bf16 and fp8 caches | Section 5 | static bars (measured) | built |
| Q8 | Perplexity and top-1 flips against bf16, beside the noise floor | Section 6 | static bars (measured) | built |
| Q9 | Which format by load and by what binds | Summary | static map | built |
| Q10 | An animation of a kernel unpacking codes in shared memory | - | the change is not the point; the measured GB/s says more | rejected |
| Q11 | A 3D roofline with formats as points | - | depth carries nothing a 2D roofline would not; the hardware course owns the roofline | rejected (link) |
| Q12 | A slider "bits per weight" predicting the step | - | only three measured formats; a slider would draw unmeasured points | rejected (the 2-bit check instead) |
