# Feeding the trainer at scale: shuffling, streaming, resuming

Notion: none yet (a link page under Topic: data-curation-and-datasets is made when the lesson is published).

Lesson 19 of the course on data curation and datasets (built 2026-12-28). Reading: sharding across ranks and workers, why the read order matters (sparrow's loss on 80 shards written in quality-bucket order), a global permutation (Megatron's shuffle index) against a shard-order shuffle plus a buffer (buckets per batch measured with Hugging Face datasets 5.2.0), what each order cost sparrow at fixed compute, streaming from object storage and prefetch (the PyTorch course owns the DataLoader), the state a loader must save to resume exactly (a CPU test of index loaders, Hugging Face streams and torchdata's StatefulDataLoader), elastic determinism, and the trade between index-based and streaming loaders. Advanced: every count and resume row, Hugging Face's saved state, the runs' contrast sets, MosaicML's shuffles, library status, and the older storage page's sections 7 to 11 and 13 with their figures and widgets.

Interactive page: `index.html`, built from `src/` (`bash src/build.sh`; see `src/README.md`).
