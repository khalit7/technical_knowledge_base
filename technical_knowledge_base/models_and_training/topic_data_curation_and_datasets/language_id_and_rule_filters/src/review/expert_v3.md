# Lesson 4 expert review v3

## Error (mine, from round 2)
**Doc 517335 is not a labeller error.** In round 2 I read only its first 700 characters. The whole page (2,718 characters) is one notice given three times: in Romanian, in English, then in French. About a third is coherent English, so the labeller's GOOD stands. Section 2's "the labeller's error ... in Romanian and French under an English title" and the summary's "2 of 80 ... real wrong drops" are wrong. Revert to **3 wrong drops in 80 (4%, Wilson 1 to 11%), all mixing English with another language**. My apologies.

## Verified
- **Section 1:** the training sentence is now correct. Softmax in the main line and hashing plus hierarchical softmax in the aside are accurate.
- **Wilson for 2/80** is 0.7 to 8.7%, but it is moot (see above).
- **Common words:** datatrove (gopher_quality_filter.py:121) and the world's rules.py:59 both use `len(STOP_WORDS & set(words)) < 2`: distinct words, case-sensitive ("The" does not count). The case-sensitivity could go in a clause.
- **Section 6, 2013-48:** the fact is right (newest crawl first; the oldest kept about 10%, and it was worse). "Worth reading tends to be crawled again and copied" is the page's own reading; FineWeb reports only more ads and keyword lists in what was kept. Mark it "likely".
- **Section 8 verdict table:** every mean, gap, spread, floor, ratio and verdict matches my recomputation.
- **"Duplicates are removed last":** correct, since the world's stage order puts dedup after the rules and quality is off. 402,084 to 345,963 matches.
- **Summary table:** one denominator, consistent with section 3.
