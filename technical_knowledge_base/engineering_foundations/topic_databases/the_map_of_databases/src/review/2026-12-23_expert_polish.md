**Can both be published: yes, after the one fix below.**

# Lesson 18 and the front page, last expert check (2026-12-23)

## Error
1. **Front page, Advanced, "Four remarks that stay here".** "start with Postgres + S3 (object storage for files and Parquet) + Redis" contradicts lesson 18, which this section now points to: begin with PostgreSQL, and take Redis only when a number asks for it. Replace the rule by: "A rule of thumb for growing (*opinion, not a sourced claim*): start with Postgres, and S3 (object storage) for files. Add Redis when the same answer is asked so often that it fills the server, a column store when analytics queries hurt, and Kafka when more than two systems need the same events."

## Part 1, changes_r3.txt: right
- **5 in a hundred.** 1,239 against 1,188 of 1,456 is 3.5 points; a new index moves the count by up to about 15 questions, 1 point (lesson 17). Wish 6 and the last table now say the same, and the 5 is marked as a rule of thumb.
- **70% row.** 14,000 of 20,000; three servers at 28,000, two left with 14,000 each: as lesson 13.
- **Wish 7 without a table format.** Agrees with lesson 15, "Which one, when?": one job writes, a total may be wrong for a moment; the two reasons for a table format are the same. 19 TB × 2 ÷ 15 = 2.5 TB.
- **CockroachDB.** 26.4.3 of 2026-12-16; no public tag of 26.3 or later. Lesson 13 now says so too.
- LSM row, VACUUM text, "wait until the standby has repeated the log": right. Nothing important lost.

## Part 2, front page
- **Facts.** I picked twenty from the removed text by hand (not at random, so that numbers and warnings are covered). Nineteen are in another lesson, in A1 to A6 or in the four remarks, among them: 2% of the throughput with a new connection per query (11), 2,133 commits (7, 13), 615 GB per 100 million vectors (17), Redis losing answered writes at a failover (16), the 1-second refresh of search engines (17), ASOF joins and feature stores (14), Kuzu archived (16), the planner written by a language model (5), leases (12), Little's law (11). Only one is nowhere else: "'no schema' becomes many schemas" (document stores). Small, no need to wait for it.
- **Atlas.** All 76 files, 59 rows and 16 claims came along. In the new page every one of 411 cells checked cites the sources of its research file. In the old page 300 did not (shifted footnotes): the move repairs that. The links that are gone are release and version pages, or have a newer address.
- **Pointers, in Chrome.** All tabs of both pages open; #rd-map, #rd-write, #rd-s7, #rd-s8, #rd-pro and #t-atlas land on their line in "What moved"; no dead anchor, no script error.
