# FSDP2: a model split over the cards

Child of Topic: pytorch-ecosystem. Notion page: `4405c17b0d0d81d09b71dc420c3df337`.

Interactive page: `index.html`, built from `src/` (`bash src/build.sh`; see `src/README.md`). Lesson 19 of the PyTorch course: what DDP keeps on every card, split parameters, one training step gathered block by block, `fully_shard` and the order of calls, traffic against memory, saving on four ranks and loading on two, clipping and 16-bit numbers on parts, and a calculation whether a model fits. Run on PyTorch 2.16.0 on processor ranks, with time and memory of one run on two cards. Tabs: Reading, Advanced (prefetching, HSDP, mixed precision, meta device, checkpoints, FSDP1), Further reading. No video.
