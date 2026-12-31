# Files and the page cache

Lesson 15 of the operating systems course (until 2026-12-31: Storage and file systems: the page cache, fsync, journaling, and checkpoints).

Notion: https://app.notion.com/p/3f05c17b0d0d8141be7acc1313570cbf (child of Topic: operating-systems)
Site: https://khalit7.github.io/technical_knowledge_base/engineering_foundations/topic_operating_systems/storage_and_file_systems/

Interactive page: `index.html`, built from `src/` (`bash src/build.sh`; see `src/README.md`). Reading (32 min, plus 7 in closed asides): inode and blocks, links and what `rm` removes, the page cache, read-ahead, dirty pages and write-back, small files against shards, O_DIRECT, requests and bytes per second with a calculator. Advanced: from the former page, devices, VFS, read-ahead and write-back in the source, direct and asynchronous I/O, data loading; two cases of the Debug lab. (fsync, atomic replacement, journals, network storage and checkpoints: lesson 16, `../surviving_a_crash/`.) Further reading.
