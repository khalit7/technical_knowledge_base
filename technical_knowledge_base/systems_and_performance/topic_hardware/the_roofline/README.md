# The roofline

Notion: https://app.notion.com/p/43a5c17b0d0d81d3b56ff233fb3e0298 (child of Topic: hardware)
Site: https://khalit7.github.io/technical_knowledge_base/systems_and_performance/topic_hardware/the_roofline/

Interactive page: `index.html`, built from `src/` (`bash src/build.sh`; see `src/README.md`). Lesson 4 of the hardware course (page title "The roofline: compute-bound or memory-bound"), on the bench (two RTX 5090s, GPU 0): arithmetic intensity, the roofline model with the bench's measured roofs (220.7 TFLOP/s bf16, 1,684 GB/s), the ridge point (131 FLOPs per byte), where decode and prefill of the course's two guest models sit, overhead as the third limit (launch costs and CUDA graphs), and kernel fusion, each measured. Tabs: Reading (six core ideas, split layout, five steppers and plots), Advanced (A1 to A9: the model's assumptions, the full sweeps, the fp32 lanes ceiling, an L2 roof, ridge points of datacenter chips, the 295/345/308 arithmetic, every decode batch, questions) and Further reading. Requires lesson 0 (Topic: hardware) and lesson 2 (Inside a GPU). No child pages, databases or video.
