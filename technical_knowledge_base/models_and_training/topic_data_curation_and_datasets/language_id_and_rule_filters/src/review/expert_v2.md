# Lesson 4 expert review v2

Script: expert_l4/band.py.

## Errors
1. **Section 1, garbled sentence:** "(sentences whose language is known); training set every number in its table and its last layer."
2. **Section 2, the Romanian summer-school page (doc 517335, 0.33)** is about 95% Romanian with an English title. The labeller's reason ("in English") is wrong, and its own prompt makes this page JUNK, so it is a right drop. Say: 2 of 80 are wrong drops, plus one labeller error. Also, the third GOOD page (2206678, 0.621) is English then Spanish: all three GOOD pages mix languages, not two.

## Doubtful
- **Summary, terminal-punctuation row:** 41% counts pages and lines, but the 18% GOOD was measured on emptied pages only, so "same pages" does not hold for it.
- **Summary, "a few of them good (code, maths, mixed languages)":** the band's GOOD pages are all mixed-language. The maths page passes language ID (0.83), and the PHP page was not sampled.

## Fixed and verified
- **Token column:** adds to 100.0%. The parts sum to 251,575,718 tokens (2,745,101 = 1.1%).
- **Short text** removed; the cookie notice is now a right drop.
- **Noise floor:** clause present. Spreads 0.0228, 0.0020, 0.0059, 0.0068, 0.0126 and verdicts 7.0, 2.7, 2.1, 4.5, 3.2 are correct, as is the reason for 0.0228 (twice the 0.0114 floor). One-seed steps carry values only.
- **Section 8:** the table matches runs.json and the epochs are beside it.
- **Gopher table:** order (paragraphs, then lines), statistics and thresholds match the code.
- **C4 table:** Google's code uses 5 words and 3 sentences, counted per line with NLTK Punkt. datatrove swaps them and uses spaCy's sentencizer for English. The six policy phrases are code only, the apostrophe is datatrove's, and the bad-word list is not implemented.
- **Section 6 opening:** two 2013-48 versions, about 10% kept and worse, over 50 statistics, 16 candidates. The 22%/41.7% clause and 53/57 check out.
- **FineWeb2:** the author is right. The paper says a close cousin requires a "lower threshold" (one sd below the median, clipped to 0.3 to 0.9).
- **lid.176:** 40,010 words (minCount 1,000), 2,040,010 rows, and "crawl" not in the vocabulary are all correct.
- **Ledger** (71/174/13, every unit has a home). Of 15 sampled depth units, only unit 73 ("kept is not clean", 17 of 64 junk) is main-line knowledge, taught in section 3 as 24% JUNK: make it core.
