Can it be published: yes, once the first replacement below is in.

1. "In a real system": flush priority is not the reason for the 17 files. While writes are stopped or slowed, RocksDB 11 raises merges to the top priority (compaction_job.cc, GetRateLimiterPriority). In my run 124 of the 227 MB of merges asked at that priority, above most flushes. With the priorities forced equal, level 0 still reached 17 files.
OLD: "although a merge should start at four: flushes have priority, and the merges come behind."
NEW: "although a merge should start at four: the merges cannot keep up."
Sources, OLD: "flushes before merges: {{Rate Limiter|https://github.com/facebook/rocksdb/wiki/Rate-Limiter}}; "
NEW: "" (delete it)

2. Section 8: the aside's run with four checkpoints has 334 bytes of log.
OLD: "162 to 205 bytes for each event in PostgreSQL's runs below"
NEW: "162 to 205 bytes for each event in PostgreSQL's rows of the next table"

Tested and true: old files are deleted only when no read uses them. With an open read all 14 old files stayed after a full merge, and the read returned all 500,000 events; one second after it closed, none were left.

The numbers fit: 7,504 + 5,705 = about 13,200; 205 + 3,727; 35 + 44 + 266; 8,192 ÷ 2.2, 58, 89. Nothing true was lost.
