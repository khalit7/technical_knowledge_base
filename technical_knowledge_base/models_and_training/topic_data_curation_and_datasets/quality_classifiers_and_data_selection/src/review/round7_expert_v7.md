# Lesson 7 expert review, v7 (2026-12-31)

**Two small wording errors; every number is right.**

## Errors
1. **"Still running" (lines 554, 626, 643).** The extraction is paused. Write "not tested here yet: the pool's extraction is paused"; line 626: "has extracted part of the crawl; when it is finished, ...".
2. **Line 160: "a page made of one sentence repeated scores like that sentence once."** Not exact: the end mark (+964, strongest feature) comes once per text, so k repeats divide its pull by about k, and the pairs across each join are new. Fix: "scores almost like that sentence once: only the end mark and the pairs across each join differ."

## Checked, right
- Section 8, NOISE FLOOR rule: C4 6.1 (floor 0.0114) and 3.2 (pooled 0.0268); Wikipedia set +0.0045, 0.3 (0.0139); held-out +0.0648, 2.02 (pooled 0.0321); 30% pair 0.022, one seed. Six verdicts follow, in the agreed wordings.
- s8_rank.py rerun: 0.784; union 31,248 at -0.141; both 10,432. Pages outside the union: 0.75, so the 0.78 sentence holds. Doubtful: -0.14 is partly a selection effect of the union (pages high on one score only are chosen by design); a clause would stop it reading as "they disagree at the top".
- Best reading follows from the page. Nit: "two other sets of positives" overstates; one is DCLM's kind, resampled. Say "Wikipedia positives, and our copy of DCLM's, lose too".
- Sections 3 to 6 and the recap: right (section 4 repeats "the Wikipedia classifier"; trim).
