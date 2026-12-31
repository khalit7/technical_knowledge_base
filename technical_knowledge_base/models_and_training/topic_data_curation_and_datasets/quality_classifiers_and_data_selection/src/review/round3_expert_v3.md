# Lesson 7 expert review, v3 (2026-12-28)

**One error, in explanation 6. Everything else checked is right.**

## Error
- **Explanation 6**: "DCLM measured its filter's gains at 1B and 7B (Tables 4 and 5)". Two problems:
  - Table 5 at 7B compares fastText variants with each other (positives and keep rates). It has no row without the filter, so it shows no gain over the unfiltered pool; only Table 4 (1B) does: 30.2 against 27.5.
  - DCLM-Baseline also beats RefinedWeb at its smallest size: 412M weights, 8B tokens, Core 18.0 against 15.1 (Table 33, which is Fig. 1 as a table; a different dataset, not the same pool unfiltered).

  The clause "whether the pick helps a model of sparrow's size there" is also garbled.

  Suggested: "DCLM measured the filter's gain over the same pool unfiltered at 1B (Table 4: 30.2 against 27.5), and DCLM-Baseline beats RefinedWeb even at 412M weights (Table 33). Nobody has measured it at sparrow's size, 7 times smaller and 50 times shorter, and this course cannot train larger."

## Checked, correct
- **Table note**: right. The 10% rows use 53.6M tokens each (53,585,223, 53,587,344 and 53,586,757), the page counts follow page length, and the 30% rows are one seed each, compared with each other.
- **Verdict list**: fair.
  - 1: the Wikipedia pick 6.1 and the OH-2.5 + ELI5 pick 3.2 against the control; Wikipedia against DCLM's 2.0, cannot tell.
  - 2: "untested at the 10% cut" holds in the sense that no 10% random control was scored on that set. Its sentence compares the two 10% picks, so "no control measured at 10%" would be clearer.
  - 3 and 4: tangled, as the text says.
  - 5: pending.
- **Section 2**: -916.9107 + 1,092.0522 = 175.1415, and /313 = 0.5596, so 175.14 and 0.560 are right.
- **Section 3**: the top-10% share in each half is 10.02% and 9.98% for OH-2.5 + ELI5, 9.95% and 10.05% for Wikipedia. "10.0%" holds. As evidence of a shared scale it is weak but true.
- **Section 4**: 0.01 / 0.19 = 5.3%, right. 4,538 is both the Wikipedia-against-DCLM overlap (analysis.json) and the held-out row count (train_info.json): a true coincidence.
- **Section 6**: the end mark's 1/N clause is right. .uk 6.4% and 7.5%, .gov 10.7% and 28.4% match analysis.json.

Nothing else new is wrong.
