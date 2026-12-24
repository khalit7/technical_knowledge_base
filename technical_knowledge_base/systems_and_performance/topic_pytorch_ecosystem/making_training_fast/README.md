# The profiler: where does the time go?

Notion: https://app.notion.com/p/3c65c17b0d0d810d9e1fdf9ec942c20d (child of Topic: pytorch-ecosystem). Reuses the old page "PyTorch performance stack: attention, torchao, memory, profiling", retitled; until December 2026 "Making training fast: profiling, memory, attention, torchao".
Site: https://khalit7.github.io/technical_knowledge_base/systems_and_performance/topic_pytorch_ecosystem/making_training_fast/

Lesson 12 of the PyTorch course, the first of Part 3, Make it fast. `index.html` is the whole page. Reading: a slow training step with four mistakes in it; clocks around its parts, PyTorch's profiler (schedule, table, timeline), five trial repairs of which three stay, the wait that moves from line to line, and when to stop. Advanced: the former page (timing, the older hunt on a Mac, data loading, optimisers, mixed precision, the loop, memory, checkpointing, fused losses, attention kernels, torchao), each part under the name of the lesson that will take it over. Memory budget: a calculator for the peak of one step. Further reading.

Reading: PyTorch 2.16.0 on one RTX 5090, December 2026. Advanced and Memory budget: PyTorch 2.14.1 and torchao 0.18.0 on an Apple M1 Pro, October 2026. Build and experiments: `src/README.md`.
