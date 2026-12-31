# Page faults, mmap and copy-on-write

Interactive page: `index.html`, built from `src/` (`bash src/build.sh`; see `src/README.md`). Lesson 9 of the operating systems course (Part 3, Sharing the memory), written on 2026-12-31. No Notion page yet.

When does memory really get used? Demand paging, the page fault by hand on the course's eight frames and counted, minor and major faults, mapping a file, shared and private mappings, fork and copy-on-write, Python's reference counts (why data loader workers grow), and when to map or to read. Tabs: Reading, Advanced (the kernel's path at a fault, mmap and copy-on-write of the former page "Virtual memory", with its section ids `rd-s4`, `rd-s5`, `rd-s7`, and the root's Debug lab case on worker memory), Further reading. No video.
