# Connecting GPUs in a node: PCIe, NVLink and collectives

Notion: https://www.notion.so/43a5c17b0d0d81e3a690d53e7e62cb29 (child of Topic: hardware; a link page, created 2026-12-18)
Site: https://khalit7.github.io/technical_knowledge_base/systems_and_performance/topic_hardware/connecting_gpus_in_a_node/

Reading 36 min, plus 6 in closed asides; Advanced 18 min. Six newcomer review rounds and a final polish (2026-12-18); every section ended at 4 or 5.

Interactive page: `index.html`, built from `src/` (`bash src/build.sh`; see `src/README.md`). Lesson 8 of the hardware course (child of Topic: hardware): how two GPUs in one machine share work and what the wire between them costs, measured on the bench (two RTX 5090s, PCIe 5.0 x8 each, no peer-to-peer). PCIe (lanes, generations, one direction against both), pinned memory (copy engines, pageable staging), the alpha-beta model (fitted to the bench's copies and NCCL calls), peer-to-peer (none on the bench: staged through host memory; four copies at once share about 49 GB/s), collectives (all-reduce, reduce-scatter, all-gather, broadcast; the ring; algbw and busbw), NVLink and NVSwitch (published, per generation, each way), and overlap (a data-parallel step of the 0.5B guest traced: compute plus the whole gradient sum). Tabs: Reading (the lesson), Advanced (every run, PCIe detail, the model at every size, NCCL's protocols, collective algorithms, NVLink generations and NVL72, DDP's missing overlap, corrections, checking your own node) and Further reading. No child pages, databases or video.
