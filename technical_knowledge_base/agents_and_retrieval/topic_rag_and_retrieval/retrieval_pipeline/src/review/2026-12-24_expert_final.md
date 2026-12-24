# Expert review, lesson 7, last look (2026-12-24)

No MUST: nothing false or misleading in the changed text. My replacements are in with their meaning unchanged, and no shortened sentence says more than was measured.

**The new statement, recomputed** (RRF with a stronger model minus RRF with MiniLM, nDCG@10, linked claims drawn together):
- bge-small: +0.009 on the 188 (−0.012 to 0.029), +0.024 on the 320 (0.003 to 0.050).
- Qwen3-Embedding: +0.008 (−0.013 to 0.027), +0.024 (0.002 to 0.050; the lower end stays above 0 with four other seeds).

The author's numbers hold; the small differences come from the draws. Weighted fusion on the 188 holds too: with bge-small +0.022, 0.000 to 0.046 linked, −0.000 to 0.046 singly. By the plan's rule, that both ranges must leave out 0, "no other merge was surely better" on the 188 is right.

**Does the wording fit?** Yes, because the next sentence gives both sets.

**MAY, summary.** "Not the best" is flat for something only one of two sets shows, and that set is SciFact's training claims, which the models may have seen (section 5's small print). Replace "It is the simple choice, not the best:" by:
"It is the simple choice, and perhaps not the best:"

**Also checked:** 84 (158 of 188), 60 and 89; 4.3 of every hundred; k = 1 with bge-small on both sets; "on most they agree" (both have a marked abstract in the first three for 153 of 188); "third box" points to the right box.
