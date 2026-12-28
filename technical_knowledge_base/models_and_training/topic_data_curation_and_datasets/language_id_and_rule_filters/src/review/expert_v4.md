# Lesson 4 expert review v4

## Error
**Section 7, step 2.** The blog (fetched 2026-12-28) gives one value per version: 0.0053 (2015-22) and 0.0058 (2013-48) in the per-crawl, better versions; 0.011 and 0.01 in the global, worse versions, "roughly doubled". It is not "0.0053 to 0.011 over all pages of the 2013-48 and 2015-22 versions". "A typical page is near 0.01" is also wrong: most pages have no duplicated line (551 of our 588 GOOD pages are under 0.01), and the tail makes the mean. Suggested: "about 0.005 in the better versions, 0.01 in the worse; with a mean of 0.01, at most about a tenth of pages can exceed 0.1."

## Doubtful
- Section 8's Answer box still says "a third less text", against 30 to 41% elsewhere.
- "Page-level stand-in for terminal punctuation" is the page's reading, not FineWeb's words.

## Verified
- **Doc 517335:** a real wrong drop. 3/80 with Wilson 1.3 to 10.5% matches "1 to 11%"; no "labeller's error" is left.
- **Section 6:** (a) to (f) are in order and match FineWeb 3.4 and 3.6. The costs 10.14%, 12.47%, 3.73%, about 22% and terminal punctuation's 30% match the paper and blog. The 0.3 reason is right.
- **Gopher:** 0.15 to 0.10 match the code (gopher_repetition_filter.py:83); the case-sensitive rule is stated.
- **C4:** 20,217, 97,466 and 19,117 match counts.json.
- **1,965 clause:** true by logic. A page the code keeps and the paper's numbers remove has at least 5 sentences in lines of 3 or more words but fewer than 3 in lines of 5 or more, so most of its sentences sit in 3- or 4-word lines.
- **Summary:** the 30% and 41% are consistent.
