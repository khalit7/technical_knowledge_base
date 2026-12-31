# One thread, thousands of waits

Site: https://khalit7.github.io/technical_knowledge_base/engineering_foundations/topic_operating_systems/event_driven_io/ (child of Topic: operating-systems)
Notion: 4475c17b0d0d81f6882cdb12d5166883

Interactive page: `index.html`, built from `src/` (`bash src/build.sh`; see `src/README.md`). Lesson 14 of the operating systems course, the last of Part 4: how does one thread serve 10,000 connections? A read waits for one, a thread for each connection and its cost, non-blocking reads, ready (select, poll), epoll, the event loop (and asyncio under await), level and edge, what stops a loop, io_uring, thread or process or loop; a look back at Part 4 with one combined problem. Tabs: Reading, Advanced (the material from the threads page: four designs in 3D, the kernel's source, runtimes, io_uring's rules, numbers of October 2026), Further reading. No video.
