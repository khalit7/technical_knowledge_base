# Expert check of the final polish (lesson 13)

## ERRORS
None.

## DOUBTFUL (optional; none blocks publishing)
1. **Section 7, "They also assume that each message comes within the 5 minutes."** "They" is both sums, but only the sum with the time last uses the cache; $0.0418 holds at any pace. Better: "The second also assumes that each message comes within 5 minutes of the one before."
2. **Section 7, aside, "only the instructions still match".** The provider writes one entry, at the marked block, and "does not write entries for any earlier position". So this holds only with a second marker at the end of the instructions; with one marker at the end of the prompt, nothing matches. Better: "and at best the instructions still match (with Anthropic, if they carry a marker of their own)". Older than the polish.

## CHECKED
- **Section 3, schedule:** matches `l13_offline.py`. Week 5's model learns from weeks 3 and 4, week 6's from 4 and 5.
- **Section 3, reason for the half repair:** my rerun on 40 data sets (scikit-learn 1.8.0, not the page's 1.10.0): with a one-week window 38 of 40 are repaired in week 5, with two weeks 21; all 40 in week 6 either way. The stored runs also give 21 for the same 40 sets, and 309 and 597 of 600.
- **The tree:** the stored means are $1,839, $417 and $1,478 in weeks 3, 4 and 6; above $1,500 in 36, 0 and 27 of 40 sets.
- **Section 4:** 640 x $10 = $6,400; 1,300 x $2 = $2,600; the difference, $3,800 in 20,000, is the table's $190 per 1,000.
- **Section 5, step 4:** in the code the second call has 2.0 s and no breaker; the figure agrees.
- **Section 6:** $66.72 / $0.00018 = 370,667 (372,321 unrounded). The peak there is 8.2 messages a second and one GPU gives 11.5, so one plus a spare suffice. $66.72 / 100,000 = $0.00067. 1,448 characters / 4 = 362.
- **Section 7, the last reply:** right. Anthropic's page (read today) says the entry is the prefix up to the marked block, and a request caches "its request content (not the response)". 2,130 + 256 + 130 = 2,516. The 5 minutes are right.
- **Section 7, moving window:** turn 6 has 11 messages.
- **Summary, Release:** the cell spans both columns, and section 8's test supports it.
- **Section 1's aside:** 378 of the 488 are the group at 40%.
- **Contradictions, repeats, clarity:** beyond the two points above, none found.

Not run: Docker, a browser, the page build.

Clear to publish
