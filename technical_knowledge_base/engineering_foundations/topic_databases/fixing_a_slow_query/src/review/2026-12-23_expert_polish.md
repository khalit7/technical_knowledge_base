# Lesson 6, final polish: expert check

**It can be published**, after one small correction.

**Section 7.** The 500 keyset screens need 4 pages (90 times), 5 (338) or 6 (72); sum 2,482.
OLD: "(Later screens need 5: here the 50 entries lie on two index pages, there on one.)"
NEW: "(Most later screens need 5: here the 50 entries lie on two index pages, there usually on one.)"

Correct:
- `log_min_duration_sample` and `log_statement_sample_rate`: names and meaning match the 18 documentation; the server accepts both.
- Bitmap Heap Scan sentence.
- The cast: PostgreSQL 18 has no operator for integer = double precision, so the integer side is converted.
- `DROP INDEX CONCURRENTLY chats_user` runs.
- 497 = 99 + 398, measured.
- 31 MB spills, 32 MB does not.
- The other passages.

My server on port 55506 is removed.
