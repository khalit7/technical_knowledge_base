# DDP: one script, several processes

Notion: https://app.notion.com/p/3c65c17b0d0d815e85aff8decd8f35ab (child of Topic: pytorch-ecosystem). Lesson 18 of the PyTorch course; formerly "Distributed PyTorch: c10d, DDP, FSDP2, DTensor, TP, PP, DCP".
Site: https://khalit7.github.io/technical_knowledge_base/systems_and_performance/topic_pytorch_ecosystem/distributed_pytorch/

HTML-only page: `index.html`, built by `src/build.sh`. Tabs: Reading (lesson 18, from zero), Advanced (the first version of this page, without its sections on FSDP2 and distributed checkpoints, which are lesson 19, `fsdp2`, now, and those on DTensor, tensor, sequence and context parallelism, pipelining and composing, which are lesson 20, `dtensor`; two 3D stages), Distributed lab (from the topic root), Further reading. The lesson was run with PyTorch 2.16.0 on two CPU processes (`src/lesson18/`); the older tabs were recorded with 2.14.1 on an Apple M1 Pro (`src/exp/`, `src/inputs/`). See `src/README.md`.
