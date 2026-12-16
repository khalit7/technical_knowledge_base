# Visual ideas for lesson 3

Built: f1 bit layouts and ranges with three training numbers marked; f2 loss curves for fp32, mixed and pure bf16 with pure bf16's unchanged-weight share; f3 logit-gradient percentiles against fp16's smallest number, unscaled and times 65,536; f4 stepper of heron's memory through one step; f5 what one heron block saves, by kind and format; f6 heron's peak memory against the batch for three settings; f7 MFU by model and setting; the course pipeline.

Not built, possible later:
- A memory timeline of one step (`torch.cuda.memory._record_memory_history`), allocations stacked over time, beside the stepper.
- The fp16 run's loss curves (unscaled and scaled) in section 3; the numbers are in `out/runs.json`.
- A rounding widget: type a weight and a move, see the bf16, fp16 and fp32 results.
