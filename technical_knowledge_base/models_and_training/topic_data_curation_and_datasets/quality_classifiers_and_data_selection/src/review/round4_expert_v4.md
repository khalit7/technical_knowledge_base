# Lesson 7 expert review, v4 (2026-12-30)

**One small error, plus one naming point. Everything else asked is right.**

## Error
- **Section 6**: "Our kept pages are still long (median 1,366 tokens against the pool's 839, section 5)". 1,366 is the median of our OH-2.5 + ELI5 classifier's top 10% (analysis.json median_ntok.ohe), which is right for that paragraph. But section 5 shows only DCLM's 1,500, so the pointer "section 5" sends the reader to a different number. Fix: "(median 1,366 tokens against the pool's 839; DCLM's top 10%: 1,500, section 5)", or drop "section 5".

## Naming point (rule)
- **Opening**: v4 dropped the recipe's exact name and keeps only "the WET pipeline for short". common_lesson asks for the world README's name: "the first pipeline without quality, on WET text". Restore it before the short form. The parenthesis "leave (WET text skips extraction) 208,398 pages" also reads awkwardly; move it after "the other stages".

## Checked, correct
- **Explanation 6**: the sentence is right. 412M / 60M = 6.9 and 8.2B / 160M = 51, so "7 times smaller and 50 times shorter" holds.
- **Verdict 2**: "no control measured at 10%, weak at 30%" is right.
- **Section 8's opening list**: each line names the right row.
  - 1, the two "Ours" rows; 2, the last column; 3, the 30% rows; 4, no row alone (it changes with 3); 5, the pending last row; 6, no row.
  - The claims match the paragraphs and the verdict list.
- **"Narrow pick"**: defined the same way in sections 7 and 8.
- **Section 2**: the formula now comes first; the reasons it is exact are right.
- **Section 6**: the 1/N clause, ".uk 6.4% and 7.5%" and the medical page (0.889 and 0.0007) are right.
- **Core's scale and "worth 2.7 points"**: right (30.2 - 27.5, DCLM Table 4).
- **FineWeb**: "15 trillion tokens from 96 snapshots" matches FineWeb's 2024 release. Later versions are larger; "as released in 2024" would be exact (optional).
- **Summary table**: the .uk rates (5.8%, 6.4%, 7.5%) match analysis.json.
- **Section 3's "about 5%"** and section 5's 22% are right.

Nothing else new is wrong.
