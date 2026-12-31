# Memory allocators

Notion: https://app.notion.com/p/3f05c17b0d0d81209ae9d856695dc958 (child of Topic: operating-systems)
Site: https://khalit7.github.io/technical_knowledge_base/engineering_foundations/topic_operating_systems/memory_allocators/

Interactive page: `index.html`, built from `src/` (`bash src/build.sh`; see `src/README.md`). Lesson 11 of the operating systems course (Part 3, Sharing the memory), rebuilt in place on 2026-12-31.

You freed it: why did the process not shrink? The allocator, a free list by hand, holes, size classes and the mmap threshold, Python's arenas, one heap per thread, other allocators, PyTorch's allocated and reserved, and how to tell a leak from a cache and from holes; then the recap of part 3. Tabs: Reading, Advanced (the former page, kept whole, with its section ids `rd-s1` to `rd-s10`, the free-list lab and the caching allocator simulator), Further reading. No video.
Real runs of the Advanced tab: Docker Desktop's Linux VM (Linux 5.10.104-linuxkit, arm64, 4 KiB pages), image `kb-os-alloc:1` (`src/Dockerfile.alloc`, from the shared `kb-os-lab:1`), 2026-10-05; the cycle-collector run (`src/exp/gc_cycles.py`) on an Apple M1 Pro, 2026-10-24.
